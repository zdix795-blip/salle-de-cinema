-- FEUX D ARTIFICE (kiki et zdix) : les poses du corps, calculees os par os.
-- Repere du corps : { droite, devant, haut }. Chaque membre recoit une direction ; le reste suit.
local Pose = {}

type V3 = { number }
type Q = { number } -- x, y, z, w

local function dot(a: V3, b: V3): number
    return a[1] * b[1] + a[2] * b[2] + a[3] * b[3]
end
local function cross(a: V3, b: V3): V3
    return { a[2] * b[3] - a[3] * b[2], a[3] * b[1] - a[1] * b[3], a[1] * b[2] - a[2] * b[1] }
end
local function unit(a: V3): V3
    local l = math.sqrt(dot(a, a))
    return if l < 1e-6 then { 0, 0, 1 } else { a[1] / l, a[2] / l, a[3] / l }
end
local function mul(a: Q, b: Q): Q
    return {
        a[4] * b[1] + a[1] * b[4] + a[2] * b[3] - a[3] * b[2],
        a[4] * b[2] - a[1] * b[3] + a[2] * b[4] + a[3] * b[1],
        a[4] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[4],
        a[4] * b[4] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3],
    }
end
local function conj(a: Q): Q
    return { -a[1], -a[2], -a[3], a[4] }
end
local function turn(q: Q, v: V3): V3
    local t = cross(q, v)
    t = { 2 * t[1], 2 * t[2], 2 * t[3] }
    local u = cross(q, t)
    return { v[1] + q[4] * t[1] + u[1], v[2] + q[4] * t[2] + u[2], v[3] + q[4] * t[3] + u[3] }
end
local function axis(a: V3, r: number): Q
    local s = math.sin(r / 2)
    return { a[1] * s, a[2] * s, a[3] * s, math.cos(r / 2) }
end
-- rotation la plus courte qui amene a sur b
local function between(a: V3, b: V3): Q
    a, b = unit(a), unit(b)
    local d = dot(a, b)
    if d < -0.9999 then
        return axis(unit(cross(a, if math.abs(a[1]) < 0.9 then { 1, 0, 0 } else { 0, 1, 0 })), math.pi)
    end
    local c = cross(a, b)
    local q = { c[1], c[2], c[3], 1 + d }
    local l = math.sqrt(q[1] ^ 2 + q[2] ^ 2 + q[3] ^ 2 + q[4] ^ 2)
    return { q[1] / l, q[2] / l, q[3] / l, q[4] / l }
end
-- quaternion dont les axes sont x, y, z (colonnes)
local function frame(x: V3, z0: V3): Q
    x = unit(x)
    local y = unit(cross(z0, x))
    local z = cross(x, y)
    local m00, m11, m22 = x[1], y[2], z[3]
    local t = m00 + m11 + m22
    local q: Q
    if t > 0 then
        local s = math.sqrt(t + 1) * 2
        q = { (y[3] - z[2]) / s, (z[1] - x[3]) / s, (x[2] - y[1]) / s, s / 4 }
    elseif m00 > m11 and m00 > m22 then
        local s = math.sqrt(1 + m00 - m11 - m22) * 2
        q = { s / 4, (y[1] + x[2]) / s, (z[1] + x[3]) / s, (y[3] - z[2]) / s }
    elseif m11 > m22 then
        local s = math.sqrt(1 + m11 - m00 - m22) * 2
        q = { (y[1] + x[2]) / s, s / 4, (z[2] + y[3]) / s, (z[1] - x[3]) / s }
    else
        local s = math.sqrt(1 + m22 - m00 - m11) * 2
        q = { (z[1] + x[3]) / s, (z[2] + y[3]) / s, s / 4, (x[2] - y[1]) / s }
    end
    return q
end
local function slerp(a: Q, b: Q, t: number): Q
    local d = a[1] * b[1] + a[2] * b[2] + a[3] * b[3] + a[4] * b[4]
    local s = if d < 0 then -1 else 1
    local q = {}
    local l = 0
    for i = 1, 4 do
        q[i] = a[i] + (b[i] * s - a[i]) * t
        l += q[i] * q[i]
    end
    l = math.sqrt(l)
    return { q[1] / l, q[2] / l, q[3] / l, q[4] / l }
end
Pose.turn, Pose.mul, Pose.conj, Pose.axis, Pose.unit, Pose.cross, Pose.dot = turn, mul, conj, axis, unit, cross, dot

-- orientation des os dans la position de repos (cote gauche ; le droit est son miroir)
-- { axe de l'os, axe z, parent }
local REST: { [string]: any } = {
    clav = { { -0.92, -0.31, -0.23 }, { 0.24, 0, -0.97 } },
    upper = { { -0.54, -0.02, -0.84 }, { 0.84, 0, -0.54 }, "clav" },
    fore = { { -0.54, 0.05, -0.84 }, { 0.84, 0, -0.54 }, "upper" },
    hand = { { -0.54, 0.05, -0.84 }, { 0.84, 0, -0.54 }, "fore" },
    thigh = { { -0.08, -0.04, -1 }, { 1, 0.04, -0.08 }, "pelvis" },
    calf = { { -0.08, -0.08, -0.99 }, { 1, 0.04, -0.08 }, "thigh" },
    foot = { { -0.04, 0.95, -0.31 }, { 1, 0.04, 0 }, "calf" },
}
local ORDER = { "upper", "fore", "hand", "thigh", "calf", "foot" }
local bind: { [string]: Q } = { pelvis = frame({ 0, 0, -1 }, { 1, 0, 0 }), chest = frame({ 0, 0, 1 }, { -1, 0, 0 }) }
for name, r in REST do
    bind[name .. "_l"] = frame(r[1], r[2])
    -- a droite : l'axe x est le miroir, l'axe z est l'oppose du miroir pour les bras, comme dans le squelette
    local x = { -r[1][1], r[1][2], r[1][3] }
    local z = if name == "thigh" or name == "calf" or name == "foot" then { r[2][1], -r[2][2], -r[2][3] } else { r[2][1], -r[2][2], -r[2][3] }
    bind[name .. "_r"] = frame(x, z)
end

local INDEX: { [string]: { [string]: number } } = {
    lucia = { clav_l = 114, clav_r = 339, pelvis = 1, s0 = 106, s1 = 107, s2 = 108, s3 = 109, s4 = 110, s5 = 111, s6 = 112, s7 = 113, upper_l = 115, fore_l = 116, hand_l = 117, upper_r = 340, fore_r = 341, hand_r = 342, thigh_l = 2, calf_l = 3, foot_l = 4, thigh_r = 38, calf_r = 39, foot_r = 40, neck = 217, neck2 = 218, neck3 = 219, head = 220 },
    jason = { clav_l = 116, clav_r = 324, pelvis = 1, s0 = 108, s1 = 109, s2 = 110, s3 = 111, s4 = 112, s5 = 113, s6 = 114, s7 = 115, upper_l = 117, fore_l = 118, hand_l = 119, upper_r = 325, fore_r = 326, hand_r = 327, thigh_l = 2, calf_l = 3, foot_l = 4, thigh_r = 39, calf_r = 40, foot_r = 41, neck = 215, neck2 = 216, neck3 = 217, head = 218 },
}
Pose.who = "lucia"
Pose.INDEX = INDEX

local now: { [string]: Q } = {}
local weight = 0.0
local sent = false

-- une pose : { upper_l = dir, fore_l = dir, hand_l = dir ou { doigts, paume }, ..., nod = angle de la tete }
-- "sym" recopie le cote gauche a droite
function Pose.sym(p: any): any
    local out = {}
    for k, v in p do
        out[k] = v
        if string.sub(k, -2) == "_l" then
            local r = string.sub(k, 1, -3) .. "_r"
            if p[r] == nil then
                if type(v[1]) == "table" then
                    out[r] = { { -v[1][1], v[1][2], v[1][3] }, { -v[2][1], v[2][2], v[2][3] } }
                else
                    out[r] = { -v[1], v[2], v[3] }
                end
            end
        end
    end
    return out
end

function Pose.mix(a: any, b: any, t: number): any
    if t <= 0 then
        return a
    elseif t >= 1 then
        return b
    end
    local out = {}
    for k, v in a do
        local w = b[k]
        if w == nil then
            out[k] = v
        elseif type(v) == "number" then
            out[k] = v + (w - v) * t
        elseif type(v[1]) == "table" and type(w[1]) == "table" then
            out[k] = { {}, {} }
            for n = 1, 2 do
                for i = 1, 3 do
                    out[k][n][i] = v[n][i] + (w[n][i] - v[n][i]) * t
                end
            end
        elseif type(v[1]) ~= "table" and type(w[1]) ~= "table" then
            out[k] = { v[1] + (w[1] - v[1]) * t, v[2] + (w[2] - v[2]) * t, v[3] + (w[3] - v[3]) * t }
        else
            out[k] = if t < 0.5 then v else w
        end
    end
    for k, w in b do
        if out[k] == nil then
            out[k] = w
        end
    end
    return out
end

local function solve(p: any): { [string]: Q }
    local out: { [string]: Q } = {}
    for _, side in { "_l", "_r" } do
        local global: { [string]: Q } = { pelvis = bind.pelvis, clav = bind["clav" .. side] }
        if p.twist ~= nil then
            global.clav = mul(axis({ 0, 0, 1 }, p.twist), global.clav)
        end
        for _, name in ORDER do
            local key = name .. side
            local want = p[key]
            local parent = REST[name][3]
            local rest = bind[key]
            local parent_rest = if parent == "pelvis" then bind.pelvis else bind[parent .. side]
            local g: Q
            if want == nil then
                g = mul(global[parent], mul(conj(parent_rest), rest))
            elseif type(want[1]) == "table" then
                -- doigts et paume : la paume est +z a gauche, -z a droite
                local s = if side == "_l" then 1 else -1
                g = frame(want[1], { want[2][1] * s, want[2][2] * s, want[2][3] * s })
            elseif name == "fore" or name == "hand" or name == "calf" or name == "foot" then
                -- suit le parent, puis se plie au plus court
                local carried = mul(global[parent], mul(conj(parent_rest), rest))
                g = mul(between(turn(carried, { 1, 0, 0 }), want), carried)
            else
                g = mul(between(turn(rest, { 1, 0, 0 }), want), rest)
            end
            global[name] = g
            if p[key] ~= nil then
                out[key] = mul(conj(global[parent]), g)
            end
        end
    end
    if p.arch ~= nil then
        -- bassin et colonne tenus droits ; arch > 0 : la poitrine se cambre
        out.pelvis = { 0, 0.70711, 0, 0.70711 }
        out.s0 = { 0, -0.70711, 0, 0.70711 }
        -- les epaules aussi : sinon les bras heritent des mouvements du jeu
        out.clav_l = mul(conj(bind.chest), bind.clav_l)
        out.clav_r = mul(conj(bind.chest), bind.clav_r)
        for i = 1, 7 do
            out["s" .. i] = axis({ 0, 0, 1 }, -p.arch / 7)
        end
    end
    if p.twist ~= nil then
        -- le buste tourne et se penche (coups de poing) ; le bassin et les jambes gardent les mouvements du jeu
        for i = 1, 7 do
            out["s" .. i] = mul(axis({ 1, 0, 0 }, p.twist / 7), axis({ 0, 0, 1 }, -((p.lean or 0) + (p.arch or 0)) / 7))
        end
        out.clav_l = mul(conj(bind.chest), bind.clav_l)
        out.clav_r = mul(conj(bind.chest), bind.clav_r)
    end
    if p.nod ~= nil then
        -- nod > 0 : la tete se releve
        local step = -p.nod / 4
        local z = { 0, 0, 1 }
        out.neck = axis(z, 0.20 + step)
        out.neck2 = axis(z, step)
        out.neck3 = axis(z, step)
        out.head = axis(z, -0.20 + step)
        if p.twist ~= nil then
            out.neck = mul(axis({ 1, 0, 0 }, -p.twist * 0.85), out.neck) -- le regard reste sur la cible
        end
    end
    return out
end

-- p = nil : le corps revient aux mouvements du jeu
function Pose.apply(ped: string, p: any, dt: number, speed: number?)
    local k = 1 - math.exp(-dt * (speed or 9))
    if p ~= nil then
        local want = solve(p)
        for key, q in want do
            now[key] = if now[key] ~= nil and weight > 0.02 then slerp(now[key], q, k) else q
        end
        for key in now do
            if want[key] == nil then
                now[key] = nil
            end
        end
        weight = math.min(1, weight + dt * 7)
    else
        weight = math.max(0, weight - dt * 5)
    end
    if weight <= 0 then
        if sent then
            sent = false
            table.clear(now)
            pcall(vise.anim.pose.clear, ped)
        end
        return
    end
    local ids = INDEX[Pose.who]
    local rows = {}
    for key, q in now do
        rows[ids[key]] = { rot = { x = q[1], y = q[2], z = q[3], w = q[4] } }
    end
    local ok, good, why = pcall(vise.anim.pose.set_many, ped, rows, { weight = weight, additive = false, ttl = 400 })
    if not sent or not ok or not good then
        if Pose.told ~= tostring(why) .. tostring(good) then
            Pose.told = tostring(why) .. tostring(good)
            vise.log("cinema pose: " .. tostring(ok) .. " " .. tostring(good) .. " " .. tostring(why))
        end
    end
    sent = true
end

-- pose d'un autre personnage : ids = numero de chaque os dans SON squelette
function Pose.other(ped: string, ids: { [string]: number }, p: any, w: number): (boolean, any, any)
    local rows, some = {}, false
    for key, q in solve(p) do
        if ids[key] ~= nil then
            rows[ids[key]] = { rot = { x = q[1], y = q[2], z = q[3], w = q[4] } }
            some = true
        end
    end
    if not some then
        return false, false, "aucun os"
    end
    return pcall(vise.anim.pose.set_many, ped, rows, { weight = w, additive = false, ttl = 300 })
end

function Pose.poids(): number
    return weight
end

function Pose.off(ped: string?)
    weight = 0
    table.clear(now)
    if ped ~= nil then
        pcall(vise.anim.pose.clear, ped)
    end
    sent = false
end

return Pose
