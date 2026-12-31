// Lecteur AC-3 (norme publique ATSC A/52) ecrit pour KIKI CINEMA : Windows 11 ne le fournit plus toujours
#pragma once
#include "ac3_tables.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <memory>
#include <vector>
class Ac3 {
    struct Bits { const uint8_t* d; size_t n, p = 0; uint32_t l(int k) { uint32_t v = 0; while (k--) { v = v << 1 | (p < n * 8 ? d[p >> 3] >> (7 - (p & 7)) & 1 : 0); ++p; } return v; } int s(int k) { int v = int(l(k)); return v & 1 << (k - 1) ? v - (1 << k) : v; } };
    struct Tab { float L[256][512], A[128][256], B[128][256], w[256]; uint8_t bande[256]; int deb[51];
        Tab() {
            const double pi = 3.14159265358979323846; auto t = [&](int N, int n, int k, double a) { return float(-2 * std::cos(2 * pi / (4.0 * N) * (2 * n + 1) * (2 * k + 1) + pi / 4 * (2 * k + 1) * (1 + a))); };
            for (int k = 0; k < 256; ++k) for (int n = 0; n < 512; ++n) L[k][n] = t(512, n, k, 0); for (int k = 0; k < 128; ++k) for (int n = 0; n < 256; ++n) { A[k][n] = t(256, n, k, -1); B[k][n] = t(256, n, k, 1); }
            auto i0 = [](double x) { double s = 1, q = 1; for (int i = 1; i < 60; ++i) { q *= x / 2 / i; s += q * q; } return s; }; double c[257], tot = 0; for (int i = 0; i <= 256; ++i) { double r = 2.0 * i / 256 - 1; tot += c[i] = i0(pi * 5 * std::sqrt(std::max(0.0, 1 - r * r))); } double s = 0; for (int i = 0; i < 256; ++i) { s += c[i]; w[i] = float(std::sqrt(s / tot)); }
            static const int d[23] = {28, 31, 34, 37, 40, 43, 46, 49, 55, 61, 67, 73, 79, 85, 97, 109, 121, 133, 157, 181, 205, 229, 253}; for (int i = 0; i < 28; ++i) deb[i] = i; for (int i = 0; i < 23; ++i) deb[28 + i] = d[i]; for (int b = 0; b < 50; ++b) for (int i = deb[b]; i < deb[b + 1]; ++i) bande[i] = uint8_t(b); for (int i = 253; i < 256; ++i) bande[i] = 49;
        } };
    static const Tab& T() { static const auto t = std::make_unique<Tab>(); return *t; }
    struct Voie { int deb = 0, fin = 0, fsnr = 0, fgain = 0, nseg = 0, off[8]{}, len[8]{}, ba[8]{}, delta = 2, ex[256]{}; uint8_t bap[256]{}; } v[7]; // 0-4 voies, 5 grave, 6 couplage
    float coef[6][256], cplm[256], reste[6][256]{}, cplco[5][18]{}; int cplbd[18]{}, cplbnd = 0; bool phs[18]{}; uint32_t alea = 1;
    std::vector<uint8_t> tampon; int k1 = 0, k2 = 0, k4 = 0; float m1[3], m2[3], m4[2];
    float hasard() { alea = alea * 1664525u + 1013904223u; return (float(alea >> 8) / 8388608.f - 1.f) * .7071f; }
    void expos(Bits& b, Voie& c, int strat, int debut, int abs_, int n, int depart) { int r = strat == 1 ? 1 : strat == 2 ? 2 : 4, i = depart, a = abs_; for (int g = 0; g < n; ++g) { int q = int(b.l(7)); int d[3] = {q / 25, q % 25 / 5, q % 5}; for (int j : d) { a = std::clamp(a + j - 2, 0, 24); for (int k = 0; k < r && i < 256; ++k) c.ex[i++] = a; } } (void)debut; }
    void allouer(Voie& c, int fs, int sdec, int fdec, int sgain, int dbk, int sol, int csnr, bool cpl, int cfl, int csl, bool grave) {
        const Tab& t = T(); int psd[256], bp[51], ex[50], ma[50]; if (c.fin <= c.deb) return; for (int i = c.deb; i < c.fin; ++i) psd[i] = 3072 - (c.ex[i] << 7); int b0 = t.bande[c.deb], b1 = t.bande[c.fin - 1] + 1;
        for (int b = b0; b < b1; ++b) { int j = std::max(t.deb[b], c.deb), f = std::min(t.deb[b + 1], c.fin), x = psd[j++]; for (; j < f; ++j) { int d = x - psd[j], a = std::min(std::abs(d) >> 1, 255); x = std::max(x, psd[j]) + LATAB[a]; } bp[b] = x; } bp[b1] = -99999; static const int FG[8] = {0x80, 0x100, 0x180, 0x200, 0x280, 0x300, 0x380, 0x400}; int fg = FG[c.fgain], fl = 0, sl = 0, d = b0, low = 0;
        auto lc = [](int a, int x, int y, int b) { if (b < 20) { if (x + 256 == y) return b < 7 ? 384 : 320; return x > y ? std::max(0, a - 64) : a; } return std::max(0, a - 128); };
        if (!cpl) {
            low = lc(low, bp[0], bp[1], 0); ex[0] = bp[0] - fg - low; low = lc(low, bp[1], bp[2], 1); ex[1] = bp[1] - fg - low; d = 7;
            for (int b = 2; b < 7; ++b) { bool q = !(grave && b == 6); if (q) low = lc(low, bp[b], bp[b + 1], b); fl = bp[b] - fg; sl = bp[b] - sgain; ex[b] = fl - low; if (q && bp[b] <= bp[b + 1]) { d = b + 1; break; } }
            for (int b = d; b < std::min(b1, 22); ++b) { if (!(grave && b == 6)) low = lc(low, bp[b], bp[b + 1], b); fl = std::max(fl - fdec, bp[b] - fg); sl = std::max(sl - sdec, bp[b] - sgain); ex[b] = std::max(fl - low, sl); } d = 22;
        } else { fl = (cfl << 8) + 768; sl = (csl << 8) + 768; }
        for (int b = d; b < b1; ++b) { fl = std::max(fl - fdec, bp[b] - fg); sl = std::max(sl - sdec, bp[b] - sgain); ex[b] = std::max(fl, sl); }
        for (int b = b0; b < b1; ++b) { if (bp[b] < dbk) ex[b] += (dbk - bp[b]) >> 2; ma[b] = std::max(ex[b], int(HTH[fs][b])); }
        if (c.delta < 2) { int b = b0; for (int s = 0; s < c.nseg; ++s) { b += c.off[s]; int q = c.ba[s] >= 4 ? (c.ba[s] - 3) * 128 : (c.ba[s] - 4) * 128; for (int k = 0; k < c.len[s]; ++k, ++b) if (b < b1) ma[b] += q; } }
        int snr = (((csnr - 15) << 4) + c.fsnr) * 4; for (int b = b0; b < b1; ++b) { int m = (std::max(ma[b] - snr - sol, 0) & 0x1fe0) + sol; for (int i = std::max(t.deb[b], c.deb); i < std::min(t.deb[b + 1], c.fin); ++i) c.bap[i] = BAPTAB[std::clamp((psd[i] - m) >> 5, 0, 63)]; }
    }
    float mantisse(Bits& b, int p) {
        switch (p) { case 1: if (!k1) { int g = b.l(5); m1[2] = float(g / 9); m1[1] = float(g % 9 / 3); m1[0] = float(g % 3); k1 = 3; } return (2 * m1[--k1] - 2) / 3; case 2: if (!k2) { int g = b.l(7); m2[2] = float(g / 25); m2[1] = float(g % 25 / 5); m2[0] = float(g % 5); k2 = 3; } return (2 * m2[--k2] - 4) / 5;
            case 3: return (2.f * b.l(3) - 6) / 7; case 4: if (!k4) { int g = b.l(7); m4[1] = float(g / 11); m4[0] = float(g % 11); k4 = 2; } return (2 * m4[--k4] - 10) / 11; case 5: return (2.f * b.l(4) - 14) / 15; }
        static const int q[16] = {0, 0, 0, 0, 0, 0, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16}; return float(b.s(q[p])) / float(1 << (q[p] - 1));
    }
public:
    int hz = 48000, voies = 0; // voies rendues : 2, ou 6 (G D C grave AG AD)
    bool etendu = false; // E-AC-3 : pas lu
    void vider() { tampon.clear(); memset(reste, 0, sizeof reste); }
    static int taille(const uint8_t* d) { static const int R[19] = {32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 384, 448, 512, 576, 640}; int f = d[4] >> 6, c = d[4] & 63; if (f == 3 || c > 37) return 0; int r = R[c >> 1]; return 2 * (f == 0 ? r * 2 : f == 2 ? r * 3 : r * 320 / 147 + (c & 1)); }
    void mettre(const uint8_t* d, size_t n) { tampon.insert(tampon.end(), d, d + n); }
    // rend 1536 instants entrelaces par trame ; faux quand il faut plus de donnees
    bool trame(std::vector<float>& o) {
        for (;;) { size_t i = 0; while (i + 1 < tampon.size() && !(tampon[i] == 0x0b && tampon[i + 1] == 0x77)) ++i; if (i) tampon.erase(tampon.begin(), tampon.begin() + i); if (tampon.size() < 8) return false; if (tampon[5] >> 3 > 10) { etendu = true; return false; } int t = taille(tampon.data()); if (!t) { tampon.erase(tampon.begin()); continue; } if (tampon.size() < size_t(t)) return false; decoder(t, o); tampon.erase(tampon.begin(), tampon.begin() + t); return true; }
    }
private:
    void decoder(int t, std::vector<float>& o) {
        Bits b{tampon.data(), size_t(t)}; b.l(32); int fs = b.l(2); b.l(6); b.l(5); b.l(3); int ac = b.l(3); if (ac & 1 && ac != 1) b.l(2); if (ac & 4) b.l(2); if (ac == 2) b.l(2); bool lfe = b.l(1); hz = fs == 0 ? 48000 : fs == 1 ? 44100 : 32000;
        for (int i = 0; i < (ac ? 1 : 2); ++i) { b.l(5); if (b.l(1)) b.l(8); if (b.l(1)) b.l(8); if (b.l(1)) b.l(7); } b.l(2); if (b.l(1)) b.l(14); if (b.l(1)) b.l(14); if (b.l(1)) { int n = b.l(6) + 1; b.p += n * 8; }
        static const int NF[8] = {2, 1, 2, 3, 3, 4, 4, 5}; const int nf = NF[ac]; voies = ac <= 2 ? 2 : 6; const size_t base = o.size(); o.resize(base + 1536 * voies, 0.f);
        // ou va chaque voie : 0 G, 1 D, 2 C, 3 grave, 4 AG, 5 AD
        static const int OU[8][5] = {{0, 1}, {0}, {0, 1}, {0, 2, 1}, {0, 1, 4}, {0, 2, 1, 4}, {0, 1, 4, 5}, {0, 2, 1, 4, 5}};
        bool cpl = false, dans[5]{}, phsu = false, rem[4]{}, sw[5]{}, di[5]{}; int cb = 0, sdec = 0, fdec = 0, sgain = 0, dbk = 0, sol = 0, csnr = 0, cfl = 0, csl = 0; for (auto& c : v) c.delta = 2, c.nseg = 0;
        for (int bl = 0; bl < 6; ++bl) {
            for (int c = 0; c < nf; ++c) sw[c] = b.l(1); for (int c = 0; c < nf; ++c) di[c] = b.l(1); for (int i = 0; i < (ac ? 1 : 2); ++i) if (b.l(1)) b.l(8); // la dynamique d'origine est gardee, comme au cinema
            if (b.l(1)) { cpl = b.l(1); for (bool& q : dans) q = false; if (cpl) { for (int c = 0; c < nf; ++c) dans[c] = b.l(1); phsu = ac == 2 && b.l(1); cb = b.l(4); int ce = b.l(4), ns = 3 + ce - cb; if (ns < 1) return; v[6].deb = 37 + 12 * cb; v[6].fin = 37 + 12 * (ce + 3); cplbnd = 1; cplbd[0] = 12; for (int s = 1; s < ns; ++s) if (b.l(1)) cplbd[cplbnd - 1] += 12; else cplbd[cplbnd++] = 12; } }
            if (cpl) { bool q = false; for (int c = 0; c < nf; ++c) if (dans[c] && b.l(1)) { q = true; int m = 3 * b.l(2); for (int i = 0; i < cplbnd; ++i) { int e = b.l(4), a = b.l(4); cplco[c][i] = std::ldexp(e == 15 ? a / 16.f : (a + 16) / 32.f, 3 - e - m); } } if (ac == 2 && phsu && q) for (int i = 0; i < cplbnd; ++i) phs[i] = b.l(1); }
            if (ac == 2 && b.l(1)) { int n = !cpl || cb > 2 ? 4 : cb > 0 ? 3 : 2; for (int i = 0; i < n; ++i) rem[i] = b.l(1); }
            int st[7]{}; if (cpl) st[6] = b.l(2); for (int c = 0; c < nf; ++c) st[c] = b.l(2); if (lfe) st[5] = b.l(1);
            for (int c = 0; c < nf; ++c) if (st[c]) { v[c].deb = 0; if (dans[c]) v[c].fin = v[6].deb; else { int q = b.l(6); if (q > 60) return; v[c].fin = 37 + 3 * (q + 12); } }
            if (cpl && st[6]) { int a = b.l(4) << 1; expos(b, v[6], st[6], 0, a, (v[6].fin - v[6].deb) / (3 << (st[6] - 1)), v[6].deb); }
            for (int c = 0; c < nf; ++c) if (st[c]) { int a = b.l(4); v[c].ex[0] = a; int e = v[c].fin - 1, n = st[c] == 1 ? e / 3 : st[c] == 2 ? (e + 3) / 6 : (e + 9) / 12; expos(b, v[c], st[c], 0, a, n, 1); b.l(2); }
            if (lfe && st[5]) { v[5].deb = 0; v[5].fin = 7; int a = b.l(4); v[5].ex[0] = a; expos(b, v[5], 1, 0, a, 2, 1); }
            if (b.l(1)) { static const int S1[4] = {15, 17, 19, 21}, F1[4] = {63, 83, 103, 123}, G1[4] = {0x540, 0x4d8, 0x478, 0x410}, D1[4] = {0, 0x700, 0x900, 0xb00}, P1[8] = {0x2f0, 0x2b0, 0x270, 0x230, 0x1f0, 0x170, 0xf0, -2048}; sdec = S1[b.l(2)]; fdec = F1[b.l(2)]; sgain = G1[b.l(2)]; dbk = D1[b.l(2)]; sol = P1[b.l(3)]; }
            if (b.l(1)) { csnr = b.l(6); if (cpl) { v[6].fsnr = b.l(4); v[6].fgain = b.l(3); } for (int c = 0; c < nf; ++c) { v[c].fsnr = b.l(4); v[c].fgain = b.l(3); } if (lfe) { v[5].fsnr = b.l(4); v[5].fgain = b.l(3); } }
            if (cpl && b.l(1)) { cfl = b.l(3); csl = b.l(3); }
            if (b.l(1)) { int q[7]{}; if (cpl) q[6] = b.l(2); for (int c = 0; c < nf; ++c) q[c] = b.l(2); auto seg = [&](int c) { if (q[c] == 1) { v[c].nseg = b.l(3) + 1; for (int s = 0; s < v[c].nseg; ++s) { v[c].off[s] = b.l(5); v[c].len[s] = b.l(4); v[c].ba[s] = b.l(3); } v[c].delta = 1; } else if (q[c] >= 2) v[c].delta = 2; }; if (cpl) seg(6); for (int c = 0; c < nf; ++c) seg(c); }
            if (b.l(1)) { int n = b.l(9); b.p += size_t(n) * 8; } if (b.p > b.n * 8) return;
            bool nul = !csnr; if (nul) { for (int c = 0; c < nf; ++c) nul &= !v[c].fsnr; if (cpl) nul &= !v[6].fsnr; if (lfe) nul &= !v[5].fsnr; }
            auto al = [&](int c) { if (nul) memset(v[c].bap, 0, 256); else allouer(v[c], fs, sdec, fdec, sgain, dbk, sol, csnr, c == 6, cfl, csl, c == 5); }; for (int c = 0; c < nf; ++c) al(c); if (cpl) al(6); if (lfe) al(5);
            memset(coef, 0, sizeof coef); k1 = k2 = k4 = 0; bool lu = false;
            for (int c = 0; c < nf; ++c) {
                for (int i = 0; i < v[c].fin; ++i) { int p = v[c].bap[i]; coef[c][i] = std::ldexp(p ? mantisse(b, p) : di[c] ? hasard() : 0.f, -v[c].ex[i]); }
                if (cpl && dans[c]) { if (!lu) { lu = true; for (int i = v[6].deb; i < v[6].fin; ++i) { int p = v[6].bap[i]; cplm[i] = p ? mantisse(b, p) : 0.f; } } }
            }
            if (lfe) for (int i = 0; i < 7; ++i) { int p = v[5].bap[i]; coef[5][i] = std::ldexp(p ? mantisse(b, p) : 0.f, -v[5].ex[i]); }
            if (cpl) for (int c = 0; c < nf; ++c) if (dans[c]) { int i = v[6].deb; for (int q = 0; q < cplbnd; ++q) { float g = cplco[c][q] * (ac == 2 && phsu && c == 1 && phs[q] ? -1.f : 1.f); for (int k = 0; k < cplbd[q]; ++k, ++i) coef[c][i] = std::ldexp((v[6].bap[i] ? cplm[i] : di[c] ? hasard() : 0.f) * g, -v[6].ex[i]); } }
            if (ac == 2) { static const int R[5] = {13, 25, 37, 61, 253}; int f = cpl ? v[6].deb : 253; f = std::min(f, std::max(v[0].fin, v[1].fin)); for (int q = 0; q < 4; ++q) if (rem[q]) for (int i = R[q]; i < std::min(R[q + 1], f); ++i) { float x = coef[0][i], y = coef[1][i]; coef[0][i] = x + y; coef[1][i] = x - y; } }
            const Tab& T_ = T(); for (int c = 0; c < 6; ++c) {
                if (c >= nf && !(c == 5 && lfe)) continue; float y[512]{}; const float* X = coef[c];
                if (c < nf && sw[c]) { for (int k = 0; k < 128; ++k) { float p = X[2 * k], q = X[2 * k + 1]; const float *m = T_.A[k], *n = T_.B[k]; for (int i = 0; i < 256; ++i) { y[i] += p * m[i]; y[256 + i] += q * n[i]; } } }
                else for (int k = 0; k < 256; ++k) if (float p = X[k]; p != 0) { const float* m = T_.L[k]; for (int i = 0; i < 512; ++i) y[i] += p * m[i]; }
                int s = c == 5 ? 3 : OU[ac][c]; float* d = o.data() + base + size_t(bl) * 256 * voies; for (int i = 0; i < 256; ++i) { float z = y[i] * T_.w[i] + reste[c][i]; reste[c][i] = y[256 + i] * T_.w[255 - i]; if (c == 5 && voies == 2) { d[i * 2] += .5f * z; d[i * 2 + 1] += .5f * z; } else if (ac == 1) d[i * 2] = d[i * 2 + 1] = z * .7071f; else { d[i * voies + s] = z; if (ac == 4 || ac == 5) if (c == nf - 1) d[i * voies + 5] = z; } }
            }
        }
    }
};
