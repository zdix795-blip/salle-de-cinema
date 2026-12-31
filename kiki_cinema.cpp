// kiki-cinema : fait passer les videos du joueur sur l'ecran de KIKI CINEMA (GTA VI 1.0.2.1), en memoire.
// Aucun fichier du jeu n'est modifie. Le module inscrit notre toile dans la liste d'ecrans du jeu, puis remplace
// les images d'un film du jeu par celles de la video choisie, decodee par Windows (Media Foundation).
// L'acces aux images de Bink vient de VISE, https://github.com/letilav0/VISE (MIT).
#define NOMINMAX
#include <windows.h>
#include <mfapi.h>
#include <mfidl.h>
#include <mfreadwrite.h>
#include <mferror.h>
#include <shellapi.h>
#include <xaudio2.h>
#include <atomic>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <deque>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <unordered_map>
#include <vise.h>
#include <algorithm>
#include "son.h"
#include "ac3.h"
#pragma comment(lib, "mfplat.lib")
#pragma comment(lib, "mfreadwrite.lib")
#pragma comment(lib, "mfuuid.lib")
#pragma comment(lib, "ole32.lib")
#pragma comment(lib, "propsys.lib")
#pragma comment(lib, "shell32.lib")
#pragma comment(lib, "xaudio2.lib")

namespace {
constexpr uint32_t DATE_JEU = 0x6af783d4, LISTE = 0x76611a0, FILM_IMAGES = 7144, W = 1920, H = 1080;
constexpr uint64_t TOILE = 0x3e5bea3fbeb0b8b7ull, TELE = 0x7b6178e02aee5083ull; // ci_toile, prop_am_tv_01a
constexpr double FORME = 13.1 / 5.6; // largeur / hauteur de la toile
const vise_host_api_v1* hote; uint8_t* jeu; HMODULE moi;
void dire(vise_log_level_t n, const char* f, ...) noexcept { char b[700]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a); if (hote) hote->log(hote->ctx, n, {b, strlen(b)}); }
template <class T> struct P { T* p = nullptr; ~P() { if (p) p->Release(); } T** operator&() { if (p) { p->Release(); p = nullptr; } return &p; } T* operator->() { return p; } operator T*() { return p; } };
uint64_t us() { static LARGE_INTEGER f = [] { LARGE_INTEGER x; QueryPerformanceFrequency(&x); return x; }(); LARGE_INTEGER t; QueryPerformanceCounter(&t); return uint64_t(double(t.QuadPart) * 1e6 / double(f.QuadPart)); }

// ---- une seance : une video, decodee par deux fils (image, son)
std::mutex m_oreille; Oreille oreille; std::atomic<float> volume{1.f}; std::atomic<uint64_t> vivant{0};
struct Image { double t; std::vector<uint8_t> px; };
struct Seance {
    std::wstring fichier; double debut = 0, duree = 0; int w = 0, h = 0, ox = 0, oy = 0;
    std::atomic<bool> arret{false}, pause{false}, fin_image{false}, fin_son{false}, erreur{false}, son_present{true}, muet{false}, fini{false}, parti{false};
    std::mutex m; std::deque<std::shared_ptr<Image>> file; std::shared_ptr<Image> vue; std::atomic<double> temps{0}; std::string souci;
    void image(); void son();
};
std::mutex m_seance; std::shared_ptr<Seance> seance; std::shared_ptr<Seance> courante() { std::lock_guard g(m_seance); return seance; }

bool ouvrir(const std::wstring& f, bool video, P<IMFSourceReader>& r, HRESULT& hr) {
    P<IMFAttributes> a; MFCreateAttributes(&a, 3); if (video) a->SetUINT32(MF_SOURCE_READER_ENABLE_ADVANCED_VIDEO_PROCESSING, TRUE); 
    hr = MFCreateSourceReaderFromURL(f.c_str(), a, &r); if (FAILED(hr)) return false;
    r->SetStreamSelection(MF_SOURCE_READER_ALL_STREAMS, FALSE); return SUCCEEDED(hr = r->SetStreamSelection(video ? MF_SOURCE_READER_FIRST_VIDEO_STREAM : MF_SOURCE_READER_FIRST_AUDIO_STREAM, TRUE));
}
void placer(IMFSourceReader* r, double t) { if (t <= 0) return; PROPVARIANT v; PropVariantInit(&v); v.vt = VT_I8; v.hVal.QuadPart = LONGLONG(t * 1e7); r->SetCurrentPosition(GUID_NULL, v); }

void Seance::image() {
    P<IMFSourceReader> r; HRESULT hr; auto rate = [&](const char* q) { std::lock_guard g(m); souci = q; erreur = true; fin_image = true; dire(VISE_LOG_WARN, "kiki-cinema: %s (0x%08lx)", q, (unsigned long)hr); };
    if (!ouvrir(fichier, true, r, hr)) return rate("video illisible par Windows");
    P<IMFMediaType> n; if (FAILED(hr = r->GetNativeMediaType(MF_SOURCE_READER_FIRST_VIDEO_STREAM, 0, &n))) return rate("pas d'image dans ce fichier");
    UINT32 nw = 0, nh = 0, an = 1, ad = 1, rot = 0; MFGetAttributeSize(n, MF_MT_FRAME_SIZE, &nw, &nh); MFGetAttributeRatio(n, MF_MT_PIXEL_ASPECT_RATIO, &an, &ad); n->GetUINT32(MF_MT_VIDEO_ROTATION, &rot);
    PROPVARIANT v; PropVariantInit(&v); if (SUCCEEDED(r->GetPresentationAttribute(MF_SOURCE_READER_MEDIASOURCE, MF_PD_DURATION, &v))) duree = double(v.uhVal.QuadPart) / 1e7; PropVariantClear(&v);
    if (!nw || !nh) return rate("taille de video inconnue"); double f = double(nw) * (ad ? double(an) / ad : 1) / nh; if (rot == 90 || rot == 270) f = 1 / f;
    // l'image garde sa forme : bandes noires en haut et en bas, ou sur les cotes
    int iw = W, ih = H; if (f > FORME) ih = int(H * FORME / f); else iw = int(W * f / FORME); if (iw > int(W) - 12) iw = W; if (ih > int(H) - 8) ih = H; iw = std::max(16, iw & ~3); ih = std::max(16, ih & ~3);
    P<IMFMediaType> t; MFCreateMediaType(&t); t->SetGUID(MF_MT_MAJOR_TYPE, MFMediaType_Video); t->SetGUID(MF_MT_SUBTYPE, MFVideoFormat_NV12); MFSetAttributeSize(t, MF_MT_FRAME_SIZE, iw, ih); MFSetAttributeRatio(t, MF_MT_PIXEL_ASPECT_RATIO, UINT32(f * ih / iw * 10000 + .5), 10000); // pixels de notre toile : sans cela Windows ajoute ses propres bandes
    t->SetUINT32(MF_MT_INTERLACE_MODE, MFVideoInterlace_Progressive); t->SetUINT32(MF_MT_YUV_MATRIX, MFVideoTransferMatrix_BT709); t->SetUINT32(MF_MT_VIDEO_NOMINAL_RANGE, MFNominalRange_16_235);
    if (FAILED(hr = r->SetCurrentMediaType(MF_SOURCE_READER_FIRST_VIDEO_STREAM, nullptr, t))) return rate("format de video non pris en charge par Windows");
    { std::lock_guard g(m); w = iw; h = ih; ox = (W - iw) / 2 & ~1; oy = (H - ih) / 2 & ~1; }
    placer(r, debut); dire(VISE_LOG_INFO, "kiki-cinema: video %ux%u (rotation %u), %.1f s, affichee en %dx%d", nw, nh, rot, duree, iw, ih);
    const size_t besoin = size_t(iw) * ih * 3 / 2; int muettes = 0;
    while (!arret) {
        { std::lock_guard g(m); if (file.size() >= 10) { } else goto lire; } Sleep(4); continue;
    lire:
        DWORD dr = 0; LONGLONG ts = 0; P<IMFSample> s; if (FAILED(hr = r->ReadSample(MF_SOURCE_READER_FIRST_VIDEO_STREAM, 0, nullptr, &dr, &ts, &s))) { if (temps <= debut + .1) return rate("lecture de la video impossible"); break; }
        if (dr & MF_SOURCE_READERF_ENDOFSTREAM) break; if (!s) { if (++muettes > 2000) break; continue; } muettes = 0;
        double q = double(ts) / 1e7; if (q < debut - .02) continue; // apres un saut, on part de l'image cle precedente
        if (parti && q < temps - .25) continue; // trop en retard : on saute l'image plutot que de ralentir
        P<IMFMediaBuffer> b; if (FAILED(s->ConvertToContiguousBuffer(&b))) continue; BYTE* d; DWORD l = 0; if (FAILED(b->Lock(&d, nullptr, &l))) continue;
        if (l >= besoin) { auto i = std::make_shared<Image>(); i->t = q; i->px.assign(d, d + besoin); std::lock_guard g(m); file.push_back(std::move(i)); } b->Unlock();
    }
    fin_image = true;
}

// les pistes de son du film, celle dans la langue du joueur d'abord
std::vector<DWORD> pistes(IMFSourceReader* r) {
    std::vector<DWORD> o; P<IMFMediaSource> src; P<IMFPresentationDescriptor> pd; wchar_t moi_[LOCALE_NAME_MAX_LENGTH]{}; GetUserDefaultLocaleName(moi_, LOCALE_NAME_MAX_LENGTH);
    if (SUCCEEDED(r->GetServiceForStream(MF_SOURCE_READER_MEDIASOURCE, GUID_NULL, IID_PPV_ARGS(&src)))) src->CreatePresentationDescriptor(&pd);
    for (DWORD i = 0; i < 64; ++i) {
        P<IMFMediaType> t; if (r->GetNativeMediaType(i, 0, &t) == MF_E_INVALIDSTREAMNUMBER) break; GUID g{}; if (!t || FAILED(t->GetGUID(MF_MT_MAJOR_TYPE, &g)) || g != MFMediaType_Audio) continue;
        bool nous = false; if (pd) { BOOL s; P<IMFStreamDescriptor> sd; wchar_t l[32]{}; if (SUCCEEDED(pd->GetStreamDescriptorByIndex(i, &s, &sd)) && SUCCEEDED(sd->GetString(MF_SD_LANGUAGE, l, 32, nullptr))) nous = !_wcsnicmp(l, moi_, 2); }
        if (nous) o.insert(o.begin() + std::count_if(o.begin(), o.end(), [](DWORD d) { return d & 0x100; }), i | 0x100); else o.push_back(i);
    }
    for (DWORD& d : o) d &= 0xff; return o;
}

void Seance::son() {
    P<IMFSourceReader> r; HRESULT hr = S_OK; int ce = 2; auto brut = std::make_unique<Ac3>(); bool lit_brut = false, ok = false; std::vector<float> dec, dec2; DWORD pa = 0; double pas44 = 0; bool piste = false;
    if (ouvrir(fichier, false, r, hr)) for (DWORD q : pistes(r)) {
        pa = q; piste = true; r->SetStreamSelection(MF_SOURCE_READER_ALL_STREAMS, FALSE); r->SetStreamSelection(pa, TRUE);
        P<IMFMediaType> n; UINT32 nc = 2; if (SUCCEEDED(r->GetNativeMediaType(pa, 0, &n))) n->GetUINT32(MF_MT_AUDIO_NUM_CHANNELS, &nc); if (!n) continue;
        for (UINT32 c : {nc >= 6 ? 6u : 2u, 2u}) {
            P<IMFMediaType> t; MFCreateMediaType(&t); t->SetGUID(MF_MT_MAJOR_TYPE, MFMediaType_Audio); t->SetGUID(MF_MT_SUBTYPE, MFAudioFormat_Float); t->SetUINT32(MF_MT_AUDIO_SAMPLES_PER_SECOND, 48000); t->SetUINT32(MF_MT_AUDIO_NUM_CHANNELS, c);
            t->SetUINT32(MF_MT_AUDIO_BITS_PER_SAMPLE, 32); t->SetUINT32(MF_MT_AUDIO_BLOCK_ALIGNMENT, c * 4); t->SetUINT32(MF_MT_AUDIO_AVG_BYTES_PER_SECOND, 48000 * c * 4);
            ce = int(c); if (ok = SUCCEEDED(hr = r->SetCurrentMediaType(pa, nullptr, t)); ok) break;
        }
        if (ok) { placer(r, debut); break; }
        // AC-3 (la plupart des films en mkv) : Windows 11 n'a plus toujours son decodeur, on prend les donnees brutes et on les lit nous-memes
        const HRESULT h0 = hr; *brut = Ac3(); GUID g{}; n->GetGUID(MF_MT_SUBTYPE, &g);
        if (SUCCEEDED(r->SetCurrentMediaType(pa, nullptr, n))) {
            for (int i = 0; i < 40 && !brut->voies && !brut->etendu && !arret; ++i) { DWORD dr = 0; LONGLONG ts = 0; P<IMFSample> s; if (FAILED(r->ReadSample(pa, 0, nullptr, &dr, &ts, &s)) || dr & MF_SOURCE_READERF_ENDOFSTREAM) break; P<IMFMediaBuffer> b; BYTE* d; DWORD l; if (!s || FAILED(s->ConvertToContiguousBuffer(&b)) || FAILED(b->Lock(&d, nullptr, &l))) continue; if (l < 200000) brut->mettre(d, l); b->Unlock(); if (l >= 200000) break; std::vector<float> x; brut->trame(x); }
            if (brut->voies) { ok = lit_brut = true; ce = brut->voies; brut->vider(); if (brut->hz != 48000) pas44 = brut->hz / 48000.0; dire(VISE_LOG_INFO, "kiki-cinema: son AC-3 lu par le mod (%d Hz)", brut->hz); PROPVARIANT v0; PropVariantInit(&v0); v0.vt = VT_I8; v0.hVal.QuadPart = LONGLONG(debut * 1e7); r->SetCurrentPosition(GUID_NULL, v0); break; }
        }
        hr = h0; dire(VISE_LOG_WARN, "kiki-cinema: format de son %08lx non lu sur la piste %lu", g.Data1, pa);
    }
    muet = piste && !ok;
    son_present = ok; if (!ok) dire(VISE_LOG_INFO, "kiki-cinema: video sans son lisible (0x%08lx)", (unsigned long)hr);
    P<IXAudio2> xa; IXAudio2MasteringVoice* ma = nullptr; IXAudio2SourceVoice* vo = nullptr; int cs = 2;
    if (SUCCEEDED(XAudio2Create(&xa)) && SUCCEEDED(xa->CreateMasteringVoice(&ma, 0, 48000, 0, nullptr, nullptr, AudioCategory_Movie))) {
        XAUDIO2_VOICE_DETAILS vd; ma->GetVoiceDetails(&vd); cs = vd.InputChannels >= 8 ? 8 : vd.InputChannels >= 6 ? 6 : 2; DWORD masque = 0; ma->GetChannelMask(&masque);
        WAVEFORMATEXTENSIBLE x{}; x.Format = {WAVE_FORMAT_EXTENSIBLE, WORD(cs), 48000, DWORD(48000 * cs * 4), WORD(cs * 4), 32, 22}; x.Samples.wValidBitsPerSample = 32; x.dwChannelMask = cs == 2 ? 3 : masque; x.SubFormat = {3, 0, 0x10, {0x80, 0, 0, 0xaa, 0, 0x38, 0x9b, 0x71}};
        if (FAILED(xa->CreateSourceVoice(&vo, &x.Format))) vo = nullptr;
    }
    dire(VISE_LOG_INFO, "kiki-cinema: son %d voies -> %s, %d sorties", ok ? ce : 0, vo ? "salle" : "pas de carte son", cs);
    auto salle = std::make_unique<Salle>(); constexpr int N = 480, NB = 8; std::vector<float> sortie[NB]; for (auto& b : sortie) b.resize(N * cs); std::vector<float> ent(N * ce), res; size_t rp = 0;
    std::vector<float> entree; double place = 0; int tour = 0; bool joue = false, bout = !ok; uint64_t envoye = 0, dern = us(); double horloge = 0; bool cale = debut <= 0;
    while (!arret) {
        if (!parti) { bool pret; { std::lock_guard g(m); pret = file.size() >= 4 || fin_image; } if (pret) parti = true; else { Sleep(4); dern = us(); continue; } }
        bool dort = pause || us() - vivant > 500000; // jeu en pause ou script arrete : la seance attend
        uint64_t mt = us(); if (!vo && !dort) horloge += double(mt - dern) / 1e6; dern = mt;
        if (vo) { if (dort && joue) { vo->Stop(); joue = false; } else if (!dort && !joue && envoye) { vo->Start(); joue = true; } XAUDIO2_VOICE_STATE st; vo->GetState(&st); horloge = double(st.SamplesPlayed) / 48000; if (st.BuffersQueued >= NB - 2) { temps = debut + horloge; Sleep(3); continue; } }
        temps = debut + horloge; bool vide; { std::lock_guard g(m); vide = file.empty(); }
        if (fin_image && vide && (bout || temps > duree + 1)) { fini = true; break; }
        if (!vo || dort) { Sleep(5); continue; }
        while (!bout && res.size() - rp < size_t(N) * ce && !arret) {
            DWORD dr = 0; LONGLONG ts = 0; P<IMFSample> s; if (FAILED(r->ReadSample(pa, 0, nullptr, &dr, &ts, &s)) || dr & MF_SOURCE_READERF_ENDOFSTREAM) { bout = true; break; }
            if (!s) continue; P<IMFMediaBuffer> b; BYTE* d; DWORD l; if (FAILED(s->ConvertToContiguousBuffer(&b)) || FAILED(b->Lock(&d, nullptr, &l))) continue;
            if (rp > 200000) { res.erase(res.begin(), res.begin() + rp); rp = 0; }
            const float* x = reinterpret_cast<float*>(d); size_t nx = l / 4; if (lit_brut) { dec.clear(); brut->mettre(d, l); while (brut->trame(dec)) { } if (brut->voies != ce || dec.empty()) { b->Unlock(); continue; } x = dec.data(); nx = dec.size();
                if (pas44 > 0) { entree.insert(entree.end(), dec.begin(), dec.end()); dec2.clear(); size_t ne = entree.size() / ce; for (; size_t(place) + 3 < ne; place += pas44) { size_t i = size_t(place); float f = float(place - double(i)); for (int c = 0; c < ce; ++c) { float p0 = entree[i * ce + c], p1 = entree[(i + 1) * ce + c], p2 = entree[(i + 2) * ce + c], p3 = entree[(i + 3) * ce + c]; dec2.push_back(p1 + .5f * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))); } } size_t q = std::min(size_t(place), ne); entree.erase(entree.begin(), entree.begin() + q * ce); place -= double(q); x = dec2.data(); nx = dec2.size(); } }
            if (!cale) { LONGLONG ec = LONGLONG(debut * 48000) - ts * 48 / 10000; if (ec >= LONGLONG(nx / ce)) nx = 0; else { cale = true; if (ec > 0) { x += ec * ce; nx -= size_t(ec) * ce; } else if (ec < 0 && ec > -480000) res.insert(res.end(), size_t(-ec) * ce, 0.f); } }
            res.insert(res.end(), x, x + nx); b->Unlock();
        }
        std::fill(ent.begin(), ent.end(), 0.f); size_t av = std::min(res.size() - rp, size_t(N) * ce); if (av) memcpy(ent.data(), res.data() + rp, av * 4); rp += av;
        Oreille o; { std::lock_guard g(m_oreille); o = oreille; } auto& b = sortie[tour]; tour = (tour + 1) % NB; salle->melanger(ent.data(), ce, b.data(), cs, N, o, volume);
        XAUDIO2_BUFFER xb{}; xb.AudioBytes = UINT32(b.size() * 4); xb.pAudioData = reinterpret_cast<BYTE*>(b.data()); vo->SubmitSourceBuffer(&xb); envoye += N;
    }
    if (vo) vo->DestroyVoice(); if (ma) ma->DestroyVoice(); fin_son = true;
}

// ---- le film du jeu dont on remplace les images
struct Plan { uint8_t* p; uint32_t alloue, pas; }; struct Jeu { Plan y, cr, cb, a, hd; }; struct Tampons { int32_t n; uint32_t yw, yh, cw, ch, num; };
struct Film { uint32_t w, h, images, num, dernier; };
struct Suivi { Jeu j[3]; Tampons t; uint8_t* source; bool notre = false; };
std::mutex m_films; std::unordered_map<Film*, Suivi> films; std::atomic<bool> arme{false}; std::atomic<Film*> notre{nullptr}; std::atomic<uint32_t> posees{0}, vus{0}, teinte{0};
using F4 = uintptr_t (*)(void*, uintptr_t, uintptr_t, uintptr_t);
struct Crochet { uint32_t rva; F4 f; F4 o; };
bool prendre(Film* f, uintptr_t s, Suivi& x) { __try { memcpy(&x.t, reinterpret_cast<void*>(s), sizeof x.t); if (x.t.n < 1 || x.t.n > 3 || f->w != W || f->h != H || f->images != FILM_IMAGES || x.t.yw < W || x.t.yh < H || x.t.cw < W / 2 || x.t.ch < H / 2) return false; memcpy(x.j, reinterpret_cast<uint8_t*>(s) + sizeof x.t, sizeof(Jeu) * x.t.n); x.source = reinterpret_cast<uint8_t*>(s); return true; } __except (1) { return false; } }
// pose une image (ou du noir) dans un jeu de plans
bool poser(const Jeu& j, const Tampons& t, const Image* i, int w, int h, int ox, int oy) {
    __try {
        for (uint32_t y = 0; y < t.yh; ++y) { uint8_t* d = j.y.p + size_t(y) * j.y.pas; int l = int(y) - oy; if (!i || l < 0 || l >= h) { memset(d, 16, t.yw); continue; } if (ox) memset(d, 16, ox); memcpy(d + ox, i->px.data() + size_t(l) * w, w); if (ox + w < int(t.yw)) memset(d + ox + w, 16, t.yw - ox - w); }
        const uint8_t* uv = i ? i->px.data() + size_t(w) * h : nullptr; alignas(16) uint8_t lr[W / 2], lb[W / 2]; const int cw = w / 2, cx = ox / 2;
        for (uint32_t y = 0; y < t.ch; ++y) {
            uint8_t *dr = j.cr.p + size_t(y) * j.cr.pas, *db = j.cb.p + size_t(y) * j.cb.pas; int l = int(y) - oy / 2; if (!i || l < 0 || l >= h / 2) { memset(dr, 128, t.cw); memset(db, 128, t.cw); continue; }
            const uint8_t* s = uv + size_t(l) * w; for (int x = 0; x < cw; ++x) { lb[x] = s[2 * x]; lr[x] = s[2 * x + 1]; }
            if (cx) { memset(dr, 128, cx); memset(db, 128, cx); } memcpy(dr + cx, lr, cw); memcpy(db + cx, lb, cw); if (cx + cw < int(t.cw)) { memset(dr + cx + cw, 128, t.cw - cx - cw); memset(db + cx + cw, 128, t.cw - cx - cw); }
        }
        return true;
    } __except (1) { return false; }
}
uint32_t numero(const Suivi& x) { __try { return reinterpret_cast<Tampons*>(x.source)->num; } __except (1) { return 0; } }
void remplacer(Film* f) {
    Suivi x; { std::lock_guard g(m_films); auto i = films.find(f); if (i == films.end()) return; if (!i->second.notre) { if (!arme.exchange(false)) return; i->second.notre = true; notre = f; posees = 0; dire(VISE_LOG_INFO, "kiki-cinema: film du jeu pris en main (%d jeux de plans, pas %u)", i->second.t.n, i->second.j[0].y.pas); } x = i->second; }
    std::shared_ptr<Image> im; int w = 0, h = 0, ox = 0, oy = 0;
    if (auto s = courante()) { std::lock_guard g(s->m); double t = s->temps + .01; while (!s->file.empty() && s->parti && (s->file.front()->t <= t || !s->vue)) { s->vue = s->file.front(); s->file.pop_front(); } im = s->vue; w = s->w; h = s->h; ox = s->ox; oy = s->oy; }
    uint32_t n = numero(x); if (n >= uint32_t(x.t.n)) n = 0; if (poser(x.j[n], x.t, im.get(), w, h, ox, oy)) ++posees;
    if (!im) { teinte = 0; return; } // couleur moyenne : l'ecran eclaire la salle
    uint64_t sy = 0, sb = 0, sr = 0, q = 0; const uint8_t *py = im->px.data(), *pc = py + size_t(w) * h; for (int y = 16; y < h; y += 36) for (int c = 16; c < w; c += 32) { sy += py[size_t(y) * w + c]; sb += pc[size_t(y / 2) * w + (c & ~1)]; sr += pc[size_t(y / 2) * w + (c & ~1) + 1]; ++q; }
    if (q) { float Y = 1.164f * (float(sy) / q - 16), b = float(sb) / q - 128, v = float(sr) / q - 128; auto o = [](float z) { return uint32_t(std::clamp(z, 0.f, 255.f)); }; float part = float(w) * h / (W * H); teinte = o((Y + 1.793f * v) * part) << 16 | o((Y - .213f * b - .533f * v) * part) << 8 | o((Y + 2.112f * b) * part); }
}
extern Crochet C[];
std::atomic<int> porteur{-1}; void envoyer(const std::string&);
uintptr_t c_fermer(void* f, uintptr_t a, uintptr_t b, uintptr_t c) { { std::lock_guard g(m_films); films.erase(static_cast<Film*>(f)); Film* x = static_cast<Film*>(f); if (notre.compare_exchange_strong(x, nullptr)) { dire(VISE_LOG_INFO, "kiki-cinema: film du jeu rendu"); porteur = -1; envoyer("{\"porteur\":-1}"); } } return C[0].o(f, a, b, c); }
uintptr_t c_tampons(void* f, uintptr_t a, uintptr_t b, uintptr_t c) { uintptr_t r = C[1].o(f, a, b, c); Suivi x; if (f && a && prendre(static_cast<Film*>(f), a, x)) { std::lock_guard g(m_films); auto i = films.find(static_cast<Film*>(f)); if (i != films.end()) x.notre = i->second.notre; films[static_cast<Film*>(f)] = x; } return r; }
uintptr_t c_image(void* f, uintptr_t a, uintptr_t b, uintptr_t c) { uintptr_t r = C[2].o(f, a, b, c); vus |= 1; remplacer(static_cast<Film*>(f)); return r; }
uintptr_t c_attente(void* f, uintptr_t a, uintptr_t b, uintptr_t c) { uintptr_t r = C[3].o(f, a, b, c); vus |= 2; if (r) remplacer(static_cast<Film*>(f)); return r; }
uint32_t rang(Film* f) { __try { return f->num; } __except (1) { return 0; } }
uintptr_t c_suivante(void* f, uintptr_t a, uintptr_t b, uintptr_t c) { if (f && f == notre && rang(static_cast<Film*>(f)) + 40 >= FILM_IMAGES) return C[5].o(f, 2, 1, 0); return C[4].o(f, a, b, c); } // le film du jeu tourne en rond
Crochet C[] = {{0x67941c0, c_fermer}, {0x6794220, c_tampons}, {0x67941c8, c_image}, {0x67941d8, c_attente}, {0x6794208, c_suivante}, {0x6794200, nullptr}};

// ---- notre toile dans la liste d'ecrans du jeu (table de hachage, groupes de 16)
struct Liste { uint32_t a, b, groupes, nombre; uint8_t* t; };
int inscrire() {
    __try {
        auto* l = reinterpret_cast<Liste*>(jeu + LISTE); uint32_t n = l->groupes; if (!n || n > 4096 || n & (n - 1) || !l->t) return -1;
        auto trouve = [&](uint64_t k) -> uint8_t* { uint32_t g = uint32_t(k) >> 7 & (n - 1); for (uint32_t q = 0; q < n; ++q, g = g + 1 & (n - 1)) { uint8_t* c = l->t + g * 0xf10ull; bool libre = false; for (int i = 0; i < 16; ++i) { if (c[i] == (k & 127) && *reinterpret_cast<uint64_t*>(c + 16 + i * 0xf0) == k) return c + 16 + i * 0xf0; libre |= c[i] == 0x80; } if (libre) return nullptr; } return nullptr; };
        if (trouve(TOILE)) return 2; uint8_t* m = trouve(TELE); if (!m || *reinterpret_cast<uint32_t*>(m + 16) != 0xa928f050 || l->nombre + 1 >= n * 14) return -2;
        uint8_t e[0xf0]; memcpy(e, m, 0xf0); memcpy(e, &TOILE, 8); memcpy(e + 8, &TOILE, 8); const uint32_t v[3] = {0x1d, W, H}; memcpy(e + 36, v, 12);
        uint32_t g = uint32_t(TOILE) >> 7 & (n - 1); for (uint32_t q = 0; q < n; ++q, g = g + 1 & (n - 1)) { uint8_t* c = l->t + g * 0xf10ull; for (int i = 0; i < 16; ++i) if (c[i] == 0x80) { memcpy(c + 16 + i * 0xf0, e, 0xf0); _ReadWriteBarrier(); c[i] = uint8_t(TOILE & 127); ++l->nombre; return 1; } }
        return -3;
    } __except (1) { return -4; }
}

// ---- le dossier des films, et la conversation avec le script
std::wstring dossier; std::vector<std::wstring> liste;
std::string u8(const std::wstring& w) { int n = WideCharToMultiByte(CP_UTF8, 0, w.data(), int(w.size()), nullptr, 0, nullptr, nullptr); std::string s(n, 0); WideCharToMultiByte(CP_UTF8, 0, w.data(), int(w.size()), s.data(), n, nullptr, nullptr); return s; }
std::string js(const std::string& s) { std::string r = "\""; for (unsigned char c : s) { if (c == '"' || c == '\\') { r += '\\'; r += char(c); } else if (c >= 32) r += char(c); } return r + "\""; }
void lister() {
    liste.clear(); CreateDirectoryW(dossier.c_str(), nullptr); WIN32_FIND_DATAW d; HANDLE h = FindFirstFileW((dossier + L"\\*").c_str(), &d);
    if (h != INVALID_HANDLE_VALUE) { do { const wchar_t* e = wcsrchr(d.cFileName, L'.'); if (!e || d.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) continue; for (auto x : {L".mp4", L".m4v", L".mov", L".mkv", L".avi", L".wmv", L".webm", L".mpg", L".mpeg", L".ts", L".3gp"}) if (!_wcsicmp(e, x)) { liste.push_back(d.cFileName); break; } } while (FindNextFileW(h, &d) && liste.size() < 200); FindClose(h); }
    std::sort(liste.begin(), liste.end(), [](auto& a, auto& b) { return _wcsicmp(a.c_str(), b.c_str()) < 0; });
}
void envoyer(const std::string& s) { hote->emit_event(hote->ctx, {"kiki_cinema_info", 16}, {s.data(), s.size()}, VISE_EVENT_EMIT_DEFERRED); }
void arreter() { std::lock_guard g(m_seance); if (seance) { seance->arret = true; seance.reset(); } }
void jouer(int n, double t) {
    if (n < 1 || n > int(liste.size())) return; arreter(); auto s = std::make_shared<Seance>(); s->fichier = dossier + L"\\" + liste[n - 1]; s->debut = std::max(0., t); s->temps = s->debut; vivant = us();
    std::thread([s] { CoInitializeEx(nullptr, COINIT_MULTITHREADED); s->image(); CoUninitialize(); }).detach(); std::thread([s] { CoInitializeEx(nullptr, COINIT_MULTITHREADED); SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_HIGHEST); s->son(); CoUninitialize(); }).detach();
    std::lock_guard g(m_seance); seance = s;
}
void VISE_CALL ordre(void*, vise_str_view_t, vise_str_view_t c) {
    std::string s(c.data, c.len); std::erase(s, '"'); char q[24]{}; float a = 0, b = 0, d = 0, e = 0, f = 0; if (sscanf_s(s.c_str(), "%23s %f %f %f %f %f", q, unsigned(sizeof q), &a, &b, &d, &e, &f) < 1) return; std::string k = q;
    if (k == "ici") { vivant = us(); std::lock_guard g(m_oreille); oreille = {a, b, d, e, f}; return; }
    if (k == "toile") { int r = inscrire(); dire(r > 0 ? VISE_LOG_INFO : VISE_LOG_WARN, "kiki-cinema: toile inscrite (%d)", r); envoyer("{\"toile\":" + std::to_string(r) + ",\"porteur\":" + std::to_string(notre.load() ? porteur.load() : -1) + "}"); }
    else if (k == "porteur") porteur = int(a);
    else if (k == "films") { lister(); std::string r = "{\"films\":["; for (size_t i = 0; i < liste.size(); ++i) r += (i ? "," : "") + js(u8(liste[i])); if (r.size() < 32000) envoyer(r + "]}"); }
    else if (k == "arme") arme = true; else if (k == "joue") jouer(int(a), b); else if (k == "stop") arreter(); else if (k == "volume") volume = std::clamp(a, 0.f, 1.5f);
    else if (k == "pause") { if (auto x = courante()) x->pause = a != 0; }
    else if (k == "dossier") { CreateDirectoryW(dossier.c_str(), nullptr); ShellExecuteW(nullptr, L"open", dossier.c_str(), nullptr, nullptr, SW_SHOWNORMAL); }
    else if (k == "etat") { auto x = courante(); char z[400]; if (!x) { envoyer("{\"etat\":\"rien\"}"); return; } size_t nf; std::string so; { std::lock_guard g(x->m); nf = x->file.size(); so = x->souci; } snprintf(z, sizeof z, "{\"etat\":\"%s\",\"t\":%.2f,\"duree\":%.2f,\"file\":%zu,\"posees\":%u,\"teinte\":%u,\"muet\":%s,\"souci\":%s}", x->erreur ? "erreur" : x->fini ? "fini" : x->parti ? "joue" : "charge", x->temps.load(), x->duree, nf, posees.load(), teinte.load(), x->muet ? "true" : "false", js(so).c_str()); envoyer(z); }
}
} // namespace

VISE_PLUGIN_ENTRY(const vise_host_api_v1* h, vise_plugin_info_v1* i) {
    if (!h || !i || h->abi_major != 1 || h->size < offsetof(vise_host_api_v1, emit_event) + 8) return VISE_ERR_ABI_MISMATCH;
    i->size = sizeof *i; i->abi_major = 1; i->abi_minor = 3; i->name = {"kiki-cinema", 11}; i->version = {"1.0.0", 5}; i->author = {"kiki", 4}; hote = h;
    vise_target_image_info_v1 t{}; t.size = sizeof t;
    if (h->target_image(h->ctx, &t) != VISE_OK || !t.base_address || t.coff_timestamp != DATE_JEU) { dire(VISE_LOG_WARN, "kiki-cinema: version du jeu non prevue, rien n'est change"); return VISE_OK; }
    jeu = reinterpret_cast<uint8_t*>(t.base_address); GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_PIN, reinterpret_cast<LPCWSTR>(&ordre), &moi);
    wchar_t c[1024]; GetModuleFileNameW(moi, c, 1024); dossier = c; for (int k = 0; k < 2; ++k) dossier.resize(dossier.find_last_of(L"\\/")); dossier += L"\\KIKI CINEMA"; CreateDirectoryW(dossier.c_str(), nullptr); 
    if (FAILED(MFStartup(MF_VERSION))) { dire(VISE_LOG_WARN, "kiki-cinema: lecteur video de Windows absent (Media Feature Pack)"); return VISE_OK; }
    for (auto& x : C) { x.o = *reinterpret_cast<F4*>(jeu + x.rva); if (!x.o) { dire(VISE_LOG_WARN, "kiki-cinema: lecteur du jeu introuvable, rien n'est change"); return VISE_OK; } }
    for (auto& x : C) if (x.f) { DWORD p; void** s = reinterpret_cast<void**>(jeu + x.rva); if (VirtualProtect(s, 8, PAGE_READWRITE, &p)) { InterlockedExchangePointer(s, reinterpret_cast<void*>(x.f)); VirtualProtect(s, 8, p, &p); } }
    vise_handle_t hd{}; vise_status_t r = h->subscribe_event(h->ctx, {"kiki_cinema", 11}, ordre, nullptr, &hd); dire(VISE_LOG_INFO, "kiki-cinema: pret (%d), films dans %s", int(r), u8(dossier).c_str());
    return VISE_OK;
}
