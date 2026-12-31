// Le son de la salle : 17 haut-parleurs places dans la piece, entendus depuis la tete du joueur.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
struct Oreille { float x = 0, y = 12, z = 2, fx = 0, fy = -1; };
class Salle {
    enum { L, C, R, SL, SR, HL, HR, BUS };
    struct HP { int bus; float x, y, z, g; };
    static constexpr HP HPS[17] = {
        {L, 5.2f, .5f, 4.3f, 1}, {C, 0, .5f, 4.0f, 1}, {R, -5.2f, .5f, 4.3f, 1},
        {SL, 7.4f, 7, 5.5f, .5f}, {SL, 7.4f, 13, 5.5f, .5f}, {SL, 7.4f, 19, 6, .5f}, {SR, -7.4f, 7, 5.5f, .5f}, {SR, -7.4f, 13, 5.5f, .5f}, {SR, -7.4f, 19, 6, .5f},
        {SL, 4, 24.8f, 6.5f, .5f}, {SR, -4, 24.8f, 6.5f, .5f},
        {HL, 3, 6, 8.7f, .45f}, {HL, 3, 12, 8.7f, .45f}, {HL, 3, 18, 8.7f, .45f}, {HR, -3, 6, 8.7f, .45f}, {HR, -3, 12, 8.7f, .45f}, {HR, -3, 18, 8.7f, .45f}};
    static constexpr int H = 8192; // memoire de chaque voie (170 ms)
    std::vector<float> m[BUS]; uint32_t p = 0;
    float bas = 0, bas2 = 0, sg = 0, sd = 0, hg = 0, hd = 0;
    float g[17][8]{}, r[17][2]{}, lp[17][2]{}, k[17][2]{}; bool pose = false;
    float mur[4][2503]{}; int mi[4]{}; float mlp[4]{};
public:
    Salle() { for (auto& v : m) v.assign(H, 0.f); }
    // e : n echantillons entrelaces de `ce` voies ; s : n echantillons de `cs` voies ; volume de 0 a 1.5
    void melanger(const float* e, int ce, float* s, int cs, int n, const Oreille& o, float volume) {
        float G[17][8]{}, D[17][2]{}, K[17][2]{};
        float nf = std::max(1e-3f, std::hypot(o.fx, o.fy)), fx = o.fx / nf, fy = o.fy / nf;
        for (int i = 0; i < 17; ++i) {
            const HP& h = HPS[i]; float dx = h.x - o.x, dy = h.y - o.y, dz = h.z - o.z, d = std::max(.5f, std::sqrt(dx * dx + dy * dy + dz * dz));
            float a = h.g * 9.f / (d + 5.f), cote = (dx * fy - dy * fx) / d, avant = (dx * fx + dy * fy) / d;
            if (cs < 6) {
                float t = (cote + 1) * .7853982f, gg = std::cos(t), gd = std::sin(t); gg = .22f + .78f * gg; gd = .22f + .78f * gd; // un peu passe d'une oreille a l'autre
                G[i][0] = a * gg; if (cs > 1) G[i][1] = a * gd; D[i][0] = std::max(0.f, cote) * 31.f; D[i][1] = std::max(0.f, -cote) * 31.f; // jusqu'a 0,65 ms
                float der = avant < 0 ? -avant * .30f : 0.f; K[i][0] = std::clamp(1.f - std::max(0.f, cote) * .55f - der, .2f, 1.f); K[i][1] = std::clamp(1.f - std::max(0.f, -cote) * .55f - der, .2f, 1.f);
            } else {
                K[i][0] = K[i][1] = 1; float az = std::atan2(cote, avant) * 57.29578f; if (h.bus == C && std::fabs(az) < 25) { G[i][2] = a; continue; }
                struct V { float az; int c; }; V v6[4] = {{-110, 4}, {-30, 0}, {30, 1}, {110, 5}}, v8[6] = {{-145, 4}, {-90, 6}, {-30, 0}, {30, 1}, {90, 7}, {145, 5}}; const V* v = cs >= 8 ? v8 : v6; int nv = cs >= 8 ? 6 : 4;
                for (int q = 0; q < nv; ++q) { float a0 = v[q].az, a1 = v[(q + 1) % nv].az, x = az; if (a1 < a0) { a1 += 360; if (x < a0) x += 360; } if (x >= a0 && x < a1) { float t = (x - a0) / (a1 - a0) * 1.5707963f; G[i][v[q].c] += a * std::cos(t); G[i][v[(q + 1) % nv].c] += a * std::sin(t); break; } }
            }
        }
        if (!pose) { memcpy(g, G, sizeof g); memcpy(r, D, sizeof r); memcpy(k, K, sizeof k); pose = true; }
        const int ne = cs < 6 ? cs : cs; const float in = 1.f / n;
        for (int j = 0; j < n; ++j) {
            const float* x = e + j * ce; float l = x[0], q = ce > 1 ? x[1] : x[0], c, sl, sr, lfe;
            if (ce >= 6) { c = x[2]; lfe = x[3]; sl = x[4]; sr = x[5]; if (ce >= 8) { sl = .7f * (sl + x[6]); sr = .7f * (sr + x[7]); } }
            else { float mid = .5f * (l + q), cot = .5f * (l - q); c = mid * .85f; l = l - mid * .45f; q = q - mid * .45f; lfe = 0; sl = cot * 1.25f + mid * .24f; sr = -cot * 1.25f + mid * .24f; }
            // les cotes et le plafond arrivent un peu apres l'ecran : la voix reste sur l'ecran, la salle enveloppe
            sg += .62f * (sl - sg); sd += .62f * (sr - sd); hg += .5f * ((sl * .8f + l * .12f) - hg); hd += .5f * ((sr * .8f + q * .12f) - hd);
            float som = .5f * (l + q) + c; bas += .0125f * (som - bas); bas2 += .0125f * (bas - bas2); float grave = bas2 * .55f + lfe * .9f;
            uint32_t w = p & (H - 1); m[L][w] = l + grave * .5f; m[C][w] = c + grave * .4f; m[R][w] = q + grave * .5f;
            uint32_t w1 = (p + 620) & (H - 1), w2 = (p + 900) & (H - 1); m[SL][w1] = sg; m[SR][w1] = sd; m[HL][w2] = hg; m[HR][w2] = hd;
            float t = (j + 1) * in, so[8]{};
            for (int i = 0; i < 17; ++i) {
                const float* b = m[HPS[i].bus].data();
                if (cs < 6) for (int u = 0; u < cs; ++u) {
                    float de = r[i][u] + (D[i][u] - r[i][u]) * t; int di = int(de); float fr = de - di;
                    float v = b[(w - di) & (H - 1)] * (1 - fr) + b[(w - di - 1) & (H - 1)] * fr; float kk = k[i][u] + (K[i][u] - k[i][u]) * t;
                    lp[i][u] += kk * (v - lp[i][u]); so[u] += lp[i][u] * (g[i][u] + (G[i][u] - g[i][u]) * t);
                } else for (int u = 0; u < cs; ++u) so[u] += b[w] * (g[i][u] + (G[i][u] - g[i][u]) * t);
            }
            // tres legere resonance de la piece
            static constexpr int TL[4] = {1583, 1811, 2141, 2503}; float ech[4]; float ent = (l + c + q) * .22f, tot = 0;
            for (int u = 0; u < 4; ++u) { ech[u] = mur[u][mi[u]]; tot += ech[u]; }
            for (int u = 0; u < 4; ++u) { float v = ent + .62f * (ech[u] - .5f * tot); mlp[u] += .35f * (v - mlp[u]); mur[u][mi[u]] = mlp[u]; mi[u] = (mi[u] + 1) % TL[u]; }
            so[0] += (ech[0] + ech[2]) * .16f; if (cs > 1) so[1] += (ech[1] + ech[3]) * .16f;
            for (int u = 0; u < ne; ++u) { float v = so[u] * volume * 1.4f; float av = std::fabs(v); if (av > .7f) v = std::copysign(.7f + .3f * std::tanh((av - .7f) / .3f), v); s[j * cs + u] = v; }
            ++p;
        }
        memcpy(g, G, sizeof g); memcpy(r, D, sizeof r); memcpy(k, K, sizeof k);
    }
};
