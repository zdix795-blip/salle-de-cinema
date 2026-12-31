--!nocheck
-- KIKI CINÉMA pour GTA VI (VISE) - V1, par kiki et zdix
--   une vraie salle : vos vidéos sur l'écran, 126 fauteuils, son tout autour, lumières qui s'éteignent
--   se suffit à lui-même. Vos films : dossier "KIKI CINEMA" du jeu (touche O devant l ecran)
-- Salle, fauteuils et textures faits par nous. Module kiki_cinema.asi (images et son) par nous ; accès aux images d'après VISE (MIT).
local TOILE, voyage, rappel = 22, nil :: any, 0.0
local PIECES = {{"ci_sol",0,0,0,true},{"ci_marches",0,0,0,true},{"ci_mur_g0",0,0,0,true},{"ci_mur_g1",0,0,0,true},{"ci_mur_d0",0,0,0,true},{"ci_mur_d1",0,0,0,true},{"ci_plafond",0,0,0,true},{"ci_scene",0,0,0,true},{"ci_ecran",0,0,0,false},{"ci_rideaux",0,0,0,false},{"ci_fond",0,0,0,true},{"ci_coque",0,0,0,false},{"ci_hall",0,0,0,true},{"ci_escalier",0,0,0,true},{"ci_comptoir",0,0,0,true},{"ci_facade",0,0,0,true},{"ci_auvent",0,0,0,true},{"ci_perron",0,0,0,true},{"ci_deco",0,0,0,false},{"ci_f2",-6.26,6.42,0,true},{"ci_f2",-4.64,6.42,0,true},{"ci_f2",4.64,6.42,0,true},{"ci_f2",6.26,6.42,0,true},{"ci_f3",-1.215,6.42,0,true},{"ci_f3",1.215,6.42,0,true},{"ci_f2",-6.26,8.14,0.34,true},{"ci_f2",-4.64,8.14,0.34,true},{"ci_f2",4.64,8.14,0.34,true},{"ci_f2",6.26,8.14,0.34,true},{"ci_f3",-1.215,8.14,0.34,true},{"ci_f3",1.215,8.14,0.34,true},{"ci_f2",-6.26,9.86,0.68,true},{"ci_f2",-4.64,9.86,0.68,true},{"ci_f2",4.64,9.86,0.68,true},{"ci_f2",6.26,9.86,0.68,true},{"ci_f3",-1.215,9.86,0.68,true},{"ci_f3",1.215,9.86,0.68,true},{"ci_f2",-6.26,11.58,1.02,true},{"ci_f2",-4.64,11.58,1.02,true},{"ci_f2",4.64,11.58,1.02,true},{"ci_f2",6.26,11.58,1.02,true},{"ci_f3",-1.215,11.58,1.02,true},{"ci_f3",1.215,11.58,1.02,true},{"ci_f2",-6.26,13.3,1.36,true},{"ci_f2",-4.64,13.3,1.36,true},{"ci_f2",4.64,13.3,1.36,true},{"ci_f2",6.26,13.3,1.36,true},{"ci_f3",-1.215,13.3,1.36,true},{"ci_f3",1.215,13.3,1.36,true},{"ci_f2",-6.26,15.02,1.7,true},{"ci_f2",-4.64,15.02,1.7,true},{"ci_f2",4.64,15.02,1.7,true},{"ci_f2",6.26,15.02,1.7,true},{"ci_f3",-1.215,15.02,1.7,true},{"ci_f3",1.215,15.02,1.7,true},{"ci_f2",-6.26,16.74,2.04,true},{"ci_f2",-4.64,16.74,2.04,true},{"ci_f2",4.64,16.74,2.04,true},{"ci_f2",6.26,16.74,2.04,true},{"ci_f3",-1.215,16.74,2.04,true},{"ci_f3",1.215,16.74,2.04,true},{"ci_f2",-6.26,18.46,2.38,true},{"ci_f2",-4.64,18.46,2.38,true},{"ci_f2",4.64,18.46,2.38,true},{"ci_f2",6.26,18.46,2.38,true},{"ci_f3",-1.215,18.46,2.38,true},{"ci_f3",1.215,18.46,2.38,true},{"ci_f2",-6.26,20.18,2.72,true},{"ci_f2",-4.64,20.18,2.72,true},{"ci_f2",4.64,20.18,2.72,true},{"ci_f2",6.26,20.18,2.72,true},{"ci_f3",-1.215,20.18,2.72,true},{"ci_f3",1.215,20.18,2.72,true}}
local LAMPES = {{-7.15,3.2,3.2,"applique"},{-7.15,3.2,1.7,"applique"},{-7.15,8.2,3.54,"applique"},{-7.15,8.2,2.04,"applique"},{-7.15,13.2,4.56,"applique"},{-7.15,13.2,3.06,"applique"},{-7.15,18.2,5.58,"applique"},{-7.15,18.2,4.08,"applique"},{-7.15,23,5.92,"applique"},{-7.15,23,4.42,"applique"},{7.15,3.2,3.2,"applique"},{7.15,3.2,1.7,"applique"},{7.15,8.2,3.54,"applique"},{7.15,8.2,2.04,"applique"},{7.15,13.2,4.56,"applique"},{7.15,13.2,3.06,"applique"},{7.15,18.2,5.58,"applique"},{7.15,18.2,4.08,"applique"},{7.15,23,5.92,"applique"},{7.15,23,4.42,"applique"},{0,5.45,7.3,"voile"},{0,8.9,7.3,"voile"},{0,12.35,7.3,"voile"},{0,15.8,7.3,"voile"},{0,19.25,7.3,"voile"},{0,22.7,7.3,"voile"},{-5,24.3,5.22,"sortie"},{5,24.3,5.22,"sortie"},{-5,30.2,2.6,"hall"},{5,30.2,2.6,"hall"},{0,31.4,5.4,"hall"},{0,29,2.1,"hall"},{-5,26.8,4.9,"hall"},{5,26.8,4.9,"hall"},{-3.4,34.6,4.4,"hall"},{3.4,34.6,4.4,"hall"},{-3.4,38.3,2.9,"auvent"},{-3.4,41.1,4.4,"auvent"},{0,38.3,2.9,"auvent"},{0,41.1,4.4,"auvent"},{3.4,38.3,2.9,"auvent"},{3.4,41.1,4.4,"auvent"},{-5.6,38.5,3.6,"neon"},{5.6,38.5,3.6,"neon"},{0,38.5,9.4,"neon"},{-1.8,38.5,6.4,"neon"},{1.8,38.5,6.4,"neon"},{-5.4,38.5,7.4,"neon"},{5.4,38.5,7.4,"neon"}}
local NOMS = { [0x2D] = "INSER", [0x2E] = "SUPPR", [0x24] = "DEBUT", [0x23] = "FIN", [0x21] = "PAGE HAUT", [0x22] = "PAGE BAS" } :: any
for k = 0, 9 do NOMS[0x30 + k], NOMS[0x60 + k] = tostring(k), "NUM " .. k end for k = 0x41, 0x5A do NOMS[k] = string.char(k) end for k = 1, 12 do NOMS[0x6F + k] = "F" .. k end
local LETTRES: { [string]: string } = {
    ["À"] = "A", ["Â"] = "A^", ["Ä"] = "A", ["Ç"] = "C", ["É"] = "E", ["È"] = "E", ["Ê"] = "E^", ["Ë"] = "E", ["Î"] = "I^", ["Ï"] = "I",
    ["Ô"] = "O^", ["Ö"] = "O", ["Ù"] = "U", ["Û"] = "U^", ["Ü"] = "U", ["â"] = "a^", ["ê"] = "e^", ["ë"] = "e", ["î"] = "i^", ["ï"] = "i",
    ["ô"] = "o^", ["ù"] = "u", ["û"] = "u^", ["Œ"] = "OE", ["œ"] = "oe", ["«"] = '"', ["»"] = '"',
}
local function ecrire(D: any, s: string, x: number, y: number, o: any)
    local sur, chapeaux = "", {}
    for c in string.gmatch(s, "[\0-\127\194-\244][\128-\191]*") do
        local r = if #c == 1 or D.text_ready(c) then c else (LETTRES[c] or "?")
        if #r == 2 and string.sub(r, 2) == "^" then
            r = string.sub(r, 1, 1)
            table.insert(chapeaux, { sur, r })
        end
        sur ..= r
    end
    D.text(sur, x, y, o)
    if #chapeaux > 0 then
        local px = o.size
        local w = D.measure(sur, px, o.bold)
        local x0 = if o.align == "center" then x - w / 2 elseif o.align == "right" then x - w else x
        for _, q in chapeaux do
            local haut = string.upper(q[2]) == q[2]
            local cx = x0 + D.measure(q[1], px, o.bold) + D.measure(q[2], px, o.bold) / 2
            D.text("^", cx, y + px * (if haut then -0.2 else 0.02), { size = px * 0.8, bold = o.bold, align = "center", color = o.color })
        end
    end
end
local ESSAI = nil :: any
-- ===== KIKI CINEMA =====
local function call(n: string, s: string, ...): (boolean, ...any) return pcall(vise.native.call, n, s, ...) end
local function temps(): number local _, t = call("MISC::GET_GAME_TIMER", "->i32") return t / 1000 end
local function noter(s: string) vise.log("cinema: " .. s) end
-- touches : changez-les ici (codes Windows) ; manette : croix droite = E
local TOUCHES = { action = 0x45, pause = 0x20, dossier = 0x4F } -- E, espace, O
local FR = true pcall(function() local ok, l = call("LOCALIZATION::GET_CURRENT_LANGUAGE", "->i32") if ok and type(l) == "number" then FR = l == 1 end end)
local function T(fr: string, en: string): string return if FR then fr else en end
local function touche_(n: string): boolean return vise.input.just_pressed(TOUCHES[n]) end
local function nom(n: string): string return if n == "pause" then T("ESPACE", "SPACE") else (NOMS[TOUCHES[n]] or "?") end
local Pose = require("kiki_cinema_pose")
local ok_ui, UI = pcall(function(): any return require("ui_kit") end)
local LIEU = { -545, -255.4, 2.45, 0 } -- centre-ville de Vice City, le parking sous le metro ; x, y, z, cap en degres
local function monde(x: number, y: number, z: number): (number, number, number) local a = math.rad(LIEU[4]) local c, s = math.cos(a), math.sin(a) return LIEU[1] + c * x - s * y, LIEU[2] + s * x + c * y, LIEU[3] + z end
local function salle(x: number, y: number, z: number): (number, number, number) local a = math.rad(LIEU[4]) local c, s = math.cos(a), math.sin(a) local u, v = x - LIEU[1], y - LIEU[2] return c * u + s * v, -s * u + c * v, z - LIEU[3] end

-- ----- la salle -----
local OBJ, attente, prets, ouvert, toile = {} :: any, {} :: any, 0, false, nil :: any
local function poser(h: any, x: number, y: number, z: number)
    local a, b, c = monde(x, y, z) call("ENTITY::SET_ENTITY_COORDS_NO_OFFSET", "h,v3,b,b,b,f32->", h, a, b, c, false, false, false, 0.0) call("ENTITY::SET_ENTITY_ROTATION", "h,v3,i32,b->", h, 0, 0, math.rad(LIEU[4]), 2, false)
end
-- portes battantes : 4 doubles portes (2 sur la rue, 2 vers la salle), elles s'ouvrent quand on approche
local RUE = 36.8 -- les portes de la rue
local PORTES, BATTANTS = { { -1.25, RUE, 0 }, { 1.25, RUE, 0 }, { -5, 25.25, 2.72 }, { 5, 25.25, 2.72 } } :: any, {} :: any
local function portes(px: number, py: number, pz: number, dt: number)
    for i, d in PORTES do
        local pres = math.abs(px - d[1]) < 1.9 and math.abs(py - d[2]) < 2.3 and pz > d[3] - .6 and pz < d[3] + 2.2
        if pres and (d.a or 0) < .02 then d.sens = if py < d[2] then 1 else -1 end
        local but = if pres then 1.5 else 0 local v = (d.a or 0) + math.clamp(but - (d.a or 0), -dt * 1.8, dt * 4.5)
        if v ~= d.a or not d.mis then d.a = v d.mis = true
            for k = 1, 2 do local b = BATTANTS[i * 2 - 2 + k] if b and b.h then call("ENTITY::SET_ENTITY_ROTATION", "h,v3,i32,b->", b.h, 0, 0, math.rad(LIEU[4]) + (if k == 1 then v * d.sens else math.pi - v * d.sens), 2, false) else d.mis = false end end
        end
    end
end
local function monter()
    for i = #attente, 1, -1 do
        local p = attente[i] local ok, st, h = call("VISE::_CREATE_RESULT", "u32->i32,h", p.dem)
        if ok and st == 2 then
            p.h = h prets += 1 call("VISE::_CREATE_RELEASE", "u32->", p.dem) call("ENTITY::FREEZE_ENTITY_POSITION", "h,b->", h, true) poser(h, p[2], p[3], p[4])
            call("ENTITY::SET_ENTITY_COLLISION", "h,b,b,b->", h, p[5], p[5], false) call("ENTITY::SET_ENTITY_LOD_DIST", "h,i32->", h, 800) if p[1] == "ci_toile" then toile = h call("ENTITY::SET_ENTITY_VISIBLE", "h,b->", h, false) end table.remove(attente, i)
        elseif ok and st == 3 then p.dem = nil p.refus = (p.refus or 0) + 1 table.remove(attente, i) if p.refus == 4 then noter("piece refusee : " .. p[1]) end end
    end
    if prets == #OBJ then return end
    local x, y, z = monde(0, 8, 3)
    for _, p in OBJ do
        if #attente >= 8 then break end
        if not p.h and not p.dem and (p.refus or 0) < 4 then local ok, r = call("VISE::_CREATE_OBJECT_TRACKED", "u64,v3,b->u32", vise.mm3_64(p[1]), x, y, z, false) if ok and type(r) == "number" and r > 0 then p.dem = r table.insert(attente, p) else break end end
    end
end
local function ouvrir() OBJ, attente, prets, ouvert = {}, {}, 0, true for _, p in PIECES do table.insert(OBJ, { p[1], p[2], p[3], p[4], p[5] }) end table.insert(OBJ, { "ci_toile", 0, 0.50, 4.25, false })
    BATTANTS = {} for _, d in PORTES do d.a, d.sens, d.mis = 0, 1, false for _, u in { -1.01, 1.01 } do local b = { "ci_porte", d[1] + u, d[2], d[3], false } table.insert(OBJ, b) table.insert(BATTANTS, b) end end
end
local function fermer() for _, p in attente do call("VISE::_CREATE_RELEASE", "u32->", p.dem) end for _, p in OBJ do if p.h then call("OBJECT::DELETE_OBJECT", "buf->", buffer.fromstring(p.h)) p.h = nil end end OBJ, attente, prets, ouvert, toile = {}, {}, 0, false, nil end
local SIEGES = {} :: any
for _, p in PIECES do for _, d in (if p[1] == "ci_f2" then { -.405, .405 } elseif p[1] == "ci_f3" then { -.81, 0, .81 } else {}) do table.insert(SIEGES, { p[2] + d, p[3], p[4] }) end end

-- ----- le film -----
local porteur, film = -1, -1 -- le film du jeu qui prete ses images : une seule place, gardee d'une seance a l'autre (le jeu n'en a que quelques-unes)
local films, choix, etat, lanceur = {} :: any, 1, {} :: any, nil :: any
local PLEIN = 1.0 -- 1 = salle allumee, 0 = noir
local function ordre(s: string) vise.events.emit("kiki_cinema", s) end
local module_vu, toile_ok = false, 0
vise.events.on("kiki_cinema_info", function(p: any)
    module_vu = true if type(p) ~= "table" then return end
    if p.films then films = p.films if choix > #films then choix = 1 end elseif p.toile then toile_ok = p.toile if p.porteur and p.porteur >= 0 then porteur = p.porteur end elseif p.porteur then porteur = -1 film = -1 elseif p.etat then etat = p end
end)
local function titre(i: number): string -- "[site] Mon.Film.2020.FRENCH.720p.mkv" devient "Mon Film (2020)"
    local brut = string.gsub(films[i] or "", "%.[%w]+$", "") local s = string.gsub(brut, "%b[]", " ") if not string.find(s, " ") or string.find(s, "%.%a+%.") then s = string.gsub(s, "[%._]", " ") end s = string.gsub(s, "_", " ")
    local a, _, an = string.find(s, "[%s%(]([12][09]%d%d)[%s%)]") if a and a > 3 then s = string.sub(s, 1, a - 1) .. " (" .. an .. ")"
    else for _, m in { "1080p", "720p", "2160p", "480p", "BluRay", "WEBRip", "x264", "x265", "H264" } do local q = string.find(s, m, 1, true) if q and q > 4 then s = string.sub(s, 1, q - 1) end end end
    s = string.gsub(string.gsub(s, "%s+", " "), "^%s*(.-)%s*$", "%1") return if #s > 0 then s else brut
end
local mot, mot_t = "", 0.0
local function dire(fr: string, en: string, s: number?) mot, mot_t = T(fr, en), temps() + (s or 4) end
local function arreter()
    lanceur = nil ordre("stop") etat = {}
    if film >= 0 then call("GRAPHICS::STOP_BINK_MOVIE", "i32->", film) film = -1 end
end
local pause = false
local function lancer(depart: number?)
    if #films == 0 then dire("Aucune vidéo dans le dossier", "No video in the folder", 4) return end
    if lanceur then return end
    if film >= 0 then pause = false ordre("pause 0") ordre(string.format("joue %d %.2f", choix, depart or 0)) etat = {} return end
    lanceur = depart or 0
end
local function projecteur(depart: number)
    local h = vise.joaat("TV/SHOW_BYB_CALF") if h >= 2147483648 then h -= 4294967296 end local f = porteur local neuf = f < 0
    for _ = 1, if neuf then 200 else 0 do local ok, r = call("GRAPHICS::_SET_BINK_MOVIE_FROM_HASH", "i32,b,b,i32,b,f32->i32", h, true, true, 0, false, 0.0) if ok and type(r) == "number" and r >= 0 then f = r break end vise.wait(0) end
    if f < 0 then dire("Le projecteur ne démarre pas", "The projector does not start") return end film, porteur = f, f ordre("porteur " .. f)
    for _ = 1, 300 do local _, e = call("GRAPHICS::_GET_BINK_MOVIE_LOAD_STATE", "i32->i32", f) if e == 2 then break end vise.wait(0) end
    call("GRAPHICS::SET_BINK_MOVIE_VOLUME", "i32,f32->", f, -100.0) if neuf then ordre("arme") end call("GRAPHICS::PLAY_BINK_MOVIE", "i32->", f) pause = false ordre("pause 0") ordre(string.format("joue %d %.2f", choix, depart)) noter("seance : film " .. choix)
end
local function heure(t: number): string t = math.floor(t) return if t >= 3600 then string.format("%d:%02d:%02d", t // 3600, t // 60 % 60, t % 60) else string.format("%d:%02d", t // 60, t % 60) end

local P, ici = { 0, 0, 0 }, false -- le joueur, dans le repere de la salle

-- ----- lumieres -----
local FORCE = { hall = { 255, 206, 150, 12.0, 40.0 }, auvent = { 255, 214, 160, 7.0, 20.0 }, neon = { 255, 130, 90, 7.0, 9.0 }, applique = { 255, 176, 100, 7.0, 16.0 }, voile = { 255, 214, 165, 15.0, 45.0 }, sortie = { 60, 255, 130, 2.5, 1.2 } } :: any
local muet_dit = nil :: any
local EXP_HALL = 2.0
local EXP, exp_mise = { 2.2, 2.6 }, false
local function lampe(x: number, y: number, z: number, r: number, g: number, b: number, portee: number, force: number)
    if force < 0.02 then return end local a, c, d = monde(x, y, z) call("GRAPHICS::DRAW_LIGHT_WITH_RANGE", "v3,i32,i32,i32,f32,f32->", a, c, d, math.floor(r), math.floor(g), math.floor(b), portee, force)
end
local function expo(v: number?) if v then call("VISE::_SET_TIMECYCLE_VAR_OVERRIDE", "u32,f32->b", vise.joaat("postfx_exposure_tweak"), v) else call("VISE::_CLEAR_TIMECYCLE_VAR_OVERRIDE", "u32->b", vise.joaat("postfx_exposure_tweak")) end end
-- sous notre toit : ni pluie ni habits mouilles (la meteo de la ville ne change pas)
local PLUIE, abri = { "gpu_fx_density_multiplier", "gpu_fx_density", "gpu_fx_heaviness", -- la pluie
    "postfx_white_balance_auto_mode_blend_scale", "postfx_white_balance_auto_mode_blend_tint_scale", "postfx_white_balance_auto_mode_blend_bias", "postfx_white_balance_auto_mode_blend_tint_bias" }, false -- la teinte du temps qu il fait
local function abriter(v: boolean)
    if v == abri then return end abri = v
    for _, n in PLUIE do if v then call("VISE::_SET_TIMECYCLE_VAR_OVERRIDE", "u32,f32->b", vise.joaat(n), 0.0) else call("VISE::_CLEAR_TIMECYCLE_VAR_OVERRIDE", "u32->b", vise.joaat(n)) end end
end
local ecran = { 0, 0, 0 } -- couleur moyenne de l'image, adoucie
local exp_v = 0.0
local function eclairer(dt: number, lieu_: string)
    abriter(lieu_ ~= "rue")
    local but = if lieu_ == "salle" then EXP[2] + (EXP[1] - EXP[2]) * PLEIN elseif lieu_ == "hall" then EXP_HALL else 0 -- l'oeil s'habitue en passant les portes
    exp_v += (but - exp_v) * math.min(1, dt * 3.5) if but > 0 or exp_v > .03 then exp_mise = true expo(exp_v) elseif exp_mise then exp_mise = false exp_v = 0 expo(nil) end
    local salle_vue, rue_vue = P[2] < 28, P[2] > 24 or not ici
    for _, l in LAMPES do local f = FORCE[l[4]] local t = l[4] if (t == "hall" or t == "auvent" or t == "neon") and not rue_vue or (t == "applique" or t == "voile" or t == "sortie") and not salle_vue then continue end local k = if t == "hall" or t == "auvent" or t == "neon" then 1 elseif l[4] == "sortie" then 1 elseif l[4] == "applique" then 0.10 + 0.90 * PLEIN else PLEIN lampe(l[1], l[2], l[3], f[1], f[2], f[3], f[4], f[5] * k) end
    lampe(-4, 4.2, 7.2, 255, 200, 140, 12, 26 * PLEIN) lampe(4, 4.2, 7.2, 255, 200, 140, 12, 26 * PLEIN)
    for i = -2, 2 do lampe(i * 2.7, 2.4, 2.6, 255, 255, 255, 5.2, TOILE) lampe(i * 2.7, 2.4, 5.9, 255, 255, 255, 5.2, TOILE) end -- la toile, eclairee de pres
    if film < 0 then return end
    local c = etat.teinte or 0 local v, k = { c // 65536, c // 256 % 256, c % 256 }, math.min(1, dt * 9) for i = 1, 3 do ecran[i] += (v[i] - ecran[i]) * k end
    local m = math.max(ecran[1], ecran[2], ecran[3], 1) local q = 255 / m for i = -1, 1 do lampe(i * 4, 3.4, 4.2, ecran[1] * q, ecran[2] * q, ecran[3] * q, 26, 30 * math.min(1, m / 160)) end -- elle renvoie sa couleur sur la salle
end

-- ----- le joueur : s'asseoir, regarder -----
local moi, qui = nil :: any, ""
local assis, cam, regard = nil :: any, nil :: any, { 0, 0 }
local pose_t = 0
local ASSIS = Pose.sym({ arch = -.10, nod = .04, upper_l = { -.36, .20, -.91 }, fore_l = { .06, .97, -.20 }, hand_l = { { .10, .97, -.20 }, { .10, .15, -.98 } }, thigh_l = { -.16, .98, .0 }, calf_l = { -.03, .06, -.99 }, foot_l = { -.10, .97, -.25 } })
local function joueur(): boolean
    local ok, h = call("PLAYER::PLAYER_PED_ID", "->h") if not ok or type(h) ~= "string" or not vise.native.handle_valid(h) then moi = nil return false end
    local a, x, y, z = call("ENTITY::GET_ENTITY_COORDS", "h,b->v3", h, true) if not a or type(x) ~= "number" then return false end
    P = { salle(x, y, z) } :: any
    if h ~= moi or qui == "" then moi = h
        local function os_(i: number) local _, u, v, w = call("ENTITY::GET_WORLD_POSITION_OF_ENTITY_BONE", "h,i32->v3", h, i) return { u or 0, v or 0, w or 0 } end
        local function loin(i: number, j: number) local u, v = os_(i), os_(j) return math.sqrt((u[1] - v[1]) ^ 2 + (u[2] - v[2]) ^ 2 + (u[3] - v[3]) ^ 2) end
        local c1, m1 = loin(38, 39), loin(39, 40) qui = if c1 > .3 and c1 < .5 and m1 > .3 and m1 < .5 then "lucia" else "jason" Pose.who = qui
    end
    return true
end
local depart = nil :: any -- d'ou part la camera quand on s'assoit : elle glisse jusqu'a sa place
local function camera(oui: boolean)
    if oui and not cam then
        local _, x, y, z = call("CAMERA::GET_FINAL_RENDERED_CAM_COORD", "->v3") local _, rx, ry, rz = call("CAMERA::GET_FINAL_RENDERED_CAM_ROT", "i32->v3", 2) if type(x) ~= "number" or type(rx) ~= "number" then return end
        local ok, id = call("CAMERA::CREATE_CAMERA_WITH_PARAMS", "u32,v3,v3,f32,b,i32->i32", vise.joaat("DEFAULT_SCRIPTED_CAMERA"), x, y, z, rx, ry, rz, 50.0, true, 2) if not ok or type(id) ~= "number" or id <= 0 then return end cam = id
        depart = { t = temps(), p = { salle(x, y, z) }, d = { salle(x - math.sin(rz) * math.cos(rx), y + math.cos(rz) * math.cos(rx), z + math.sin(rx)) } }
        call("CAMERA::SET_CAM_COORD", "i32,v3,b->", cam, x, y, z, false) call("CAMERA::SET_CAM_ACTIVE", "i32,b->", cam, true) call("CAMERA::RENDER_SCRIPT_CAMS", "b,b,i32,b,b,i32->", true, false, 0, true, false, 0)
    elseif not oui and cam then call("CAMERA::RENDER_SCRIPT_CAMS", "b,b,i32,b,b,i32->", false, true, 700, true, false, 0) call("CAMERA::DESTROY_CAM", "i32,b->", cam, false) cam = nil end
end
-- assis : camera de dos, comme dans le jeu ; elle tourne autour du personnage (souris ou joystick) et passe au-dessus des dossiers
local RECUL, EPAULE, cam_z, jeu_rot = 1.85, .55, nil :: any, nil :: any
local function loin_(s: any): number return math.clamp((s[2] - 6) / 9, 0, 1) end -- 0 au premier rang, 1 a partir du sixieme
local function dossier_haut(y: number): number local n = (y - 5.4) / 1.72 if n < 0 then return .9 end local q = n % 1 return math.min(8, math.floor(n)) * .34 + (if q > .6 or n > 9 then 1.36 else 1.2) end -- hauteur a depasser a cet endroit
local function suivre(s: any)
    -- la camera du jeu tourne toujours dessous (souris ou joystick, avec les reglages du joueur) : on reprend ses mouvements
    local _, gx, _, gz = call("CAMERA::GET_GAMEPLAY_CAM_ROT", "i32->v3", 2)
    if type(gx) == "number" and type(gz) == "number" then
        if jeu_rot and temps() - pose_t > .3 then local d = (gz - jeu_rot[2] + math.pi) % (2 * math.pi) - math.pi if math.abs(d) < 1.2 then regard[1] = (regard[1] + d + math.pi) % (2 * math.pi) - math.pi regard[2] = math.clamp(regard[2] + gx - jeu_rot[1], -1.0, .55) end end
        jeu_rot = { gx, gz }
    end
    local h, v = math.pi + regard[1], regard[2] local dx, dy, dz = -math.sin(h) * math.cos(v), math.cos(h) * math.cos(v), math.sin(v)
    local tx, ty, tz = s[1], s[2] - .05, s[3] + 1.50 -- juste au-dessus de la tete
    local x, y, z = tx - dx * RECUL + math.cos(h) * EPAULE, ty - dy * RECUL + math.sin(h) * EPAULE, tz - dz * RECUL
    x, y = math.clamp(x, -7.05, 7.05), math.clamp(y, 1.6, 24.5) z = math.clamp(z, dossier_haut(y), 7.6) cam_z = if cam_z then cam_z + (z - cam_z) * .15 else z z = cam_z
    if depart then local k = math.min(1, (temps() - depart.t) / .8) if k >= 1 then depart = nil else k = k * k * (3 - 2 * k) local o, e = depart.p, depart.d
        dx, dy, dz = (e[1] - o[1]) * (1 - k) + dx * k, (e[2] - o[2]) * (1 - k) + dy * k, (e[3] - o[3]) * (1 - k) + dz * k x, y, z = o[1] + (x - o[1]) * k, o[2] + (y - o[2]) * k, o[3] + (z - o[3]) * k end end
    local a, b, c = monde(x, y, z) local u, w, q = monde(x + dx * 5, y + dy * 5, z + dz * 5) call("CAMERA::SET_CAM_COORD", "i32,v3,b->", cam, a, b, c, false) call("CAMERA::POINT_CAM_AT_COORD", "i32,v3->", cam, u, w, q)
end
local SIEGE = { 0, .03, .48 } -- le bassin par rapport au fauteuil
local tourne_t, tourne_c = -9.0, 0.0
local function tourner() -- le personnage et la camera du jeu regardent dans la meme direction : sinon, en se levant, on tourne le dos au film
    if temps() - tourne_t > .4 or not moi then return end
    call("ENTITY::SET_ENTITY_HEADING", "h,f32->", moi, tourne_c) call("PED::SET_PED_DESIRED_HEADING", "h,f32->", moi, tourne_c) call("CAMERA::_CUT_GAMEPLAY_CAM_TO_RELATIVE_HEADING_AND_PITCH", "f32,f32->", 0.0, 0.0)
end
local function placer(x: number, y: number, z: number, cap: number, pench: number)
    local a, b, c = monde(x, y, z) call("ENTITY::SET_ENTITY_COORDS_NO_OFFSET", "h,v3,b,b,b,f32->", moi, a, b, c, false, false, false, 0.0) call("ENTITY::SET_ENTITY_ROTATION", "h,v3,i32,b->", moi, pench, 0, math.rad(LIEU[4]) + cap, 2, false)
    if pench == 0 then local q = math.rad(LIEU[4]) + cap tourne_t, tourne_c = temps(), math.atan2(math.sin(q), math.cos(q)) end
end
local function asseoir(s: any)
    assis, regard, pose_t = s, { 0, -.01 - .13 * loin_(s) }, temps() call("TASK::CLEAR_PED_TASKS", "h->", moi) call("ENTITY::SET_ENTITY_COLLISION", "h,b,b,b->", moi, false, false, false) call("ENTITY::FREEZE_ENTITY_POSITION", "h,b->", moi, true)
    placer(s[1] + SIEGE[1], s[2] + SIEGE[2], s[3] + SIEGE[3], math.pi, math.rad(14))
    cam_z, jeu_rot = nil, nil camera(true) if cam then call("CAMERA::SET_CAM_FOV", "i32,f32->", cam, 61 - 10 * loin_(s)) end
end
local function lever()
    if not assis then return end local s = assis assis = nil camera(false) if not moi then Pose.off(nil) return end
    placer(s[1], s[2] - .78, s[3] + 1.02, math.pi, 0) call("ENTITY::SET_ENTITY_COLLISION", "h,b,b,b->", moi, true, true, false) call("ENTITY::FREEZE_ENTITY_POSITION", "h,b->", moi, false)
end
local function siege(): any -- le fauteuil libre le plus proche
    if ici and P[2] > 4.6 then local m, r = .95, nil for _, s in SIEGES do local d = math.sqrt((P[1] - s[1]) ^ 2 + (P[2] - s[2] + .55) ^ 2) if d < m and math.abs(P[3] - s[3] - 1) < .6 then m, r = d, s end end return r end return nil
end
local function ecran_proche(): boolean return ici and not assis and P[2] > .2 and (P[2] < 5.0 or P[2] < 6.6 and not siege()) end
local retour = nil :: any
local function entrer() if assis then return end local _, x, y, z = call("ENTITY::GET_ENTITY_COORDS", "h,b->v3", moi, true) if not ici then retour = { x, y, z } end voyage = { 0, 4.0, 1.05 } end
local function sortir() lever() if retour then call("ENTITY::SET_ENTITY_COORDS_NO_OFFSET", "h,v3,b,b,b,f32->", moi, retour[1], retour[2], retour[3], false, false, false, 0.0) end end

local volume = 10
pcall(function() local v = vise.storage.get("volume") if type(v) == "number" then volume = math.clamp(v, 0, 15) end end)
local demandes = {} :: any
local function changer_volume(d: number) volume = math.clamp(volume + d, 0, 15) pcall(vise.storage.set, "volume", volume) ordre("volume " .. volume / 10) end

-- ----- les messages a l'ecran -----
if ok_ui then
    local D = UI.draw
    UI.hud(function(dt: number)
        if not moi or not (ici or temps() < mot_t) then return end
        local k, L = nom("action"), {} :: any
        if temps() < mot_t then table.insert(L, { mot, { 255, 214, 120 } })
        elseif assis then
            local s = temps() - pose_t if s < 7 or pause or temps() < rappel then
                table.insert(L, { string.format(T("%s : se lever     %s : pause     flèches : reculer / avancer", "%s: stand up     %s: pause     arrows: back / forward"), k, nom("pause")), { 255, 255, 255 } })
                if film >= 0 and etat.t then table.insert(L, { (if pause then T("PAUSE   ", "PAUSED   ") else "") .. heure(etat.t) .. " / " .. heure(etat.duree or 0), { 255, 214, 120 } }) end
            end
        elseif ecran_proche() then
            if film >= 0 then table.insert(L, { T("Touche " .. k .. " : arrêter le film", "Key " .. k .. ": stop the film"), { 255, 255, 255 } })
            elseif not module_vu then table.insert(L, { T("Il manque plugins/kiki_cinema.asi (dossier plugins du zip)", "plugins/kiki_cinema.asi is missing (plugins folder of the zip)"), { 255, 150, 120 } })
            else
                if #films == 0 then table.insert(L, { T("Aucune vidéo pour l'instant", "No video yet"), { 255, 214, 120 } })
                else table.insert(L, { (if #films > 1 then "<   " else "") .. string.sub(titre(choix), 1, 60) .. (if #films > 1 then "   >" else ""), { 255, 214, 120 } }) table.insert(L, { T("Touche " .. k .. " : lancer la vidéo", "Key " .. k .. ": start the video"), { 130, 255, 140 } }) end
                table.insert(L, { string.format(T("%s : ajouter mes vidéos     haut / bas : volume %d %%", "%s: add my videos     up / down: volume %d %%"), nom("dossier"), volume * 10), { 255, 255, 255 } })
            end
        elseif siege() then table.insert(L, { T("Touche " .. k .. " : s'asseoir", "Key " .. k .. ": sit down"), { 255, 255, 255 } }) end
        for i, m in L do local x, y = D.width() / 2, D.height() * .78 + i * 40 ecrire(D, m[1], x + 2, y + 2, { size = 28, bold = true, align = "center", color = { 0, 0, 0, .8 } }) ecrire(D, m[1], x, y, { size = 28, bold = true, align = "center", color = { m[2][1], m[2][2], m[2][3], 1 } }) end
    end)
end

-- ----- a chaque image -----
local BLOQUES = {} for _, n in { "INPUT_SPRINT", "INPUT_JUMP", "INPUT_ATTACK", "INPUT_ATTACK2", "INPUT_AIM", "INPUT_MELEE_ATTACK_LIGHT", "INPUT_MELEE_ATTACK_HEAVY", "INPUT_MELEE_ATTACK_ALTERNATE", "INPUT_COVER", "INPUT_DUCK", "INPUT_ENTER", "INPUT_SELECT_WEAPON", "INPUT_MOVE_LR", "INPUT_MOVE_UD", "INPUT_RELOAD" } do table.insert(BLOQUES, vise.joaat(n)) end
local toile_vue = false
local t_sec, TELEPHONE = 0.0, vise.joaat("INPUT_PHONE")
local t_etat, t_films, demande_toile, panne = 0, 0, false, false
local function pad(b: string): boolean return vise.input.pad_just_pressed(b) and not vise.input.pad_is_down("LB") end
local function vivre(dt: number)
    tourner()
    if not joueur() then return end
    ici = ouvert and math.abs(P[1]) < 7.9 and P[2] > -.4 and P[2] < 25.2 and P[3] > -1 and P[3] < 9.5
    if not demande_toile then demande_toile = true ordre("toile") ordre("films") ordre("volume " .. volume / 10) end
    while #demandes > 0 do local d = table.remove(demandes, 1) if d == "entrer" then entrer() elseif d == "sortir" then sortir() elseif d == "joue" then lancer() else arreter() end end
    local loin = math.sqrt(P[1] ^ 2 + (P[2] - 12) ^ 2 + P[3] ^ 2)
    if not ouvert and (loin < 150 or voyage) then toile_vue = false ouvrir() elseif ouvert and loin > 220 and not voyage then arreter() lever() fermer() abriter(false) end
    if voyage then -- on attend que la salle soit montee avant d'y poser le joueur
        monter() if prets == #OBJ then local v = voyage voyage = nil placer(v[1], v[2], v[3], 0, 0) call("CAMERA::SET_GAMEPLAY_CAM_RELATIVE_HEADING", "f32,f32->", 0.0, 1.0) end return
    end
    if not ouvert then return end
    monter() portes(P[1], P[2], P[3] - 1, dt)
    -- le noir se fait en 4 secondes quand le film part, la lumiere revient a la fin
    PLEIN = math.clamp(PLEIN + (if film >= 0 then -dt / 4 else dt / 3), 0, 1)
    local _, cx, cy, cz = call("CAMERA::GET_FINAL_RENDERED_CAM_COORD", "->v3") local _, _, _, cr = call("CAMERA::GET_FINAL_RENDERED_CAM_ROT", "i32->v3", 2) if type(cx) ~= "number" or type(cr) ~= "number" then return end
    local ox, oy, oz = salle(cx, cy, cz) local a = cr - math.rad(LIEU[4])
    eclairer(dt, if math.abs(ox) > 7.7 or oz < -.5 or oz > 9.2 or oy < -.2 or oy > RUE then "rue" elseif oy < 25.25 then "salle" else "hall")
    local montre = film >= 0 and etat.t ~= nil if toile and montre ~= toile_vue then toile_vue = montre call("ENTITY::SET_ENTITY_VISIBLE", "h,b->", toile, montre) end -- sans film : l'ecran d'accueil, juste derriere
    if film >= 0 then
        if toile then call("GRAPHICS::_UPDATE_BINK_MOVIE_ON_ENTITY", "h,i32,i32->b", toile, 0, film) end
        ordre(string.format("ici %.2f %.2f %.2f %.3f %.3f", ox, oy, oz, -math.sin(a), math.cos(a)))
        if temps() > t_etat then t_etat = temps() + .1 ordre("etat")
            if etat.etat == "erreur" then arreter() dire("Windows ne sait pas lire cette vidéo (essayez en mp4)", "Windows cannot read this video (try mp4)", 6) elseif etat.etat == "fini" then arreter() dire("Fin de la séance", "The end")
            elseif etat.muet and etat.etat == "joue" and muet_dit ~= film then muet_dit = film dire("Le son de cette vidéo (DTS ou Dolby Plus) n'est pas lisible : préférez AAC, MP3 ou AC3", "This video's sound (DTS or Dolby Plus) cannot be read: use AAC, MP3 or AC3", 8) end end
    end
    if abri and temps() > t_sec then t_sec = temps() + 3 call("PED::CLEAR_PED_WETNESS", "h->", moi) end
    if assis or ecran_proche() then call("PAD::DISABLE_CONTROL_ACTION", "i32,u32,b->", 0, TELEPHONE, false) end -- la fleche du haut regle le volume, elle ne sort pas le telephone
    local touche = touche_("action") or pad("DPAD_RIGHT")
    if assis then
        local s = assis for _, b in BLOQUES do call("PAD::DISABLE_CONTROL_ACTION", "i32,u32,b->", 0, b, false) end
        placer(s[1] + SIEGE[1], s[2] + SIEGE[2], s[3] + SIEGE[3], math.pi, math.rad(14)) Pose.apply(moi, ASSIS, dt)
        if cam then suivre(s) end
        if (touche_("pause") or pad("DPAD_LEFT")) and film >= 0 then pause = not pause ordre("pause " .. (if pause then 1 else 0)) end
        if film >= 0 and etat.t then local d = if vise.input.just_pressed(0x25) then -10 elseif vise.input.just_pressed(0x27) then 10 else 0 if d ~= 0 then rappel = temps() + 3 local v = math.max(0, etat.t + d) if v < (etat.duree or 1e9) - 1 then lancer(v) end end end
        if touche then lever() end
        local _, m = call("ENTITY::IS_ENTITY_DEAD", "h,b->b", moi, false) if m == true then lever() end
    else
        if Pose.poids() > 0 then Pose.apply(moi, nil, dt) end
        if ecran_proche() then
            if temps() > t_films then t_films = temps() + 2 ordre("films") end -- une video deposee dans le dossier apparait toute seule
            if touche_("dossier") then ordre("dossier") end if vise.input.just_pressed(0x26) or pad("DPAD_UP") then changer_volume(1) elseif vise.input.just_pressed(0x28) or pad("DPAD_DOWN") then changer_volume(-1) end
            if film < 0 and #films > 1 then local d = if vise.input.just_pressed(0x25) then -1 elseif vise.input.just_pressed(0x27) or pad("DPAD_LEFT") then 1 else 0 if d ~= 0 then choix = (choix - 1 + d) % #films + 1 end end
            if touche then if film >= 0 then arreter() else lancer() end end
        elseif touche then local s = siege() if s then asseoir(s) end end
    end
end
vise.on_tick(function(dt: number)
    if not vise.native.available() then return end
    local ok, e = pcall(vivre, dt) if not ok and not panne then panne = true noter("ERREUR " .. tostring(e)) end if ok_ui then pcall(UI.tick, dt) end
end)
-- ----- le parking d'origine : le jeu n'y gare plus de voitures, et celles restees dans le batiment en sortent -----
local parking, t_parking, rang, enlevees = false, 0.0, 0, 0
local R1, R2, R3, R4 = buffer.create(16), buffer.create(16), buffer.create(16), buffer.create(32)
local function garer(oui: boolean) local x, y, z = monde(-8.5, -1, -2) local u, v, w = monde(8.5, RUE - .4, 12) parking = not oui call("VEHICLE::SET_ALL_VEHICLE_GENERATORS_ACTIVE_IN_AREA", "v3,v3,b->", math.min(x, u), math.min(y, v), z, math.max(x, u), math.max(y, v), w, oui) end
local function degager(h: any)
    local ok, ex = call("ENTITY::DOES_ENTITY_EXIST", "h->b", h) if not ok or ex ~= true then return end
    local _, type_ = call("ENTITY::GET_ENTITY_TYPE", "h->i32", h) if type_ ~= 2 then return end
    local _, libre = call("VEHICLE::IS_VEHICLE_SEAT_FREE", "h,i32->b", h, -1) if libre ~= true then return end
    local _, sienne = call("PLAYER::GET_PLAYERS_LAST_VEHICLE", "->h") local _, mission = call("ENTITY::IS_ENTITY_A_MISSION_ENTITY", "h->b", h)
    if h == sienne or mission ~= false then -- celle du joueur ou d'un mod : remise dans la rue, devant l'entree
        local x, y, z = monde(-6, RUE + 9, 1.2) call("ENTITY::SET_ENTITY_COORDS_NO_OFFSET", "h,v3,b,b,b,f32->", h, x, y, z, false, false, false, 0.0) call("ENTITY::SET_ENTITY_ROTATION", "h,v3,i32,b->", h, 0, 0, math.rad(LIEU[4] + 90), 2, false)
    else call("ENTITY::SET_ENTITY_AS_MISSION_ENTITY", "h,b,b->", h, true, true) call("VEHICLE::DELETE_VEHICLE", "buf->", buffer.fromstring(h)) end
    enlevees += 1 if enlevees <= 12 then noter("voiture sortie du batiment") end
end
local function balayer() -- une rangee par image
    rang = (rang + 1) % 24 local y = .8 + rang * 1.5
    for i = -4, 4 do local a, b, c = monde(i * 1.55, y, 9) local u, v, w = monde(i * 1.55, y, -1.5)
        local ok, id = call("SHAPETEST::START_EXPENSIVE_SYNCHRONOUS_SHAPE_TEST_LOS_PROBE", "v3,v3,i32,h,i32->i32", a, b, c, u, v, w, 2, moi, 7)
        if ok and id then buffer.writeu32(R1, 0, 0) call("SHAPETEST::GET_SHAPE_TEST_RESULT", "i32,buf,buf,buf,buf,b->u32", id, R1, R2, R3, R4, false) if buffer.readu8(R1, 0) ~= 0 then degager(buffer.readstring(R4, 0, 16)) end end end
end
vise.on_tick(function() if not vise.native.available() then return end
    if not ouvert then if parking then garer(true) end return end
    if temps() > t_parking then t_parking = temps() + 5 garer(false) end
    if moi and P and math.abs(P[1]) < 45 and P[2] > -35 and P[2] < 75 then pcall(balayer) end
end)
vise.on_unload(function() if parking then pcall(garer, true) end end)
vise.on_tick(function() if lanceur then local d = lanceur projecteur(d) lanceur = nil end end)
-- ----- le repere sur la carte : "Salle de cinema" devant l'entree ; il part avec le mod -----
local ok_gui, GUI = pcall(function(): any return require("game_ui") end)
local repere, t_repere = nil :: any, 0.0
local function reperer()
    if not ok_gui or temps() < t_repere then return end t_repere = temps() + 5
    if repere then local ok, x, y = call("MAP::GET_BLIP_COORDS", "i32->v3", repere) if not ok or x ~= 0 or y ~= 0 then return end pcall(GUI.remove_blip, repere) repere = nil end
    local style: any, souci: any
    local ok, e = pcall(function()
        local s, e1 = GUI.map.sprite("kiki_cinema", { image = "kiki_cinema/carte.png", shape = "circle", fit = "cover", rim = 8, rim_color = 0xFFD680 }) souci = e1
        style, e1 = GUI.map.style("kiki_cinema", { sprite = s, size = 1.2 }) souci = souci or e1
        local x, y, z = monde(0, RUE + 1.8, 1) repere, e1 = GUI.map.blip({ x = x, y = y, z = z }, { style = style, text = T("Salle de cinéma", "Cinema") }) souci = souci or e1
    end)
    noter("repere : " .. tostring(repere) .. " " .. tostring(if ok then souci else e))
end
vise.on_tick(function() if vise.native.available() then reperer() end end)
vise.on_unload(function() pcall(function() GUI.close_all() end) end)
vise.on_unload(function() pcall(function() arreter() if exp_mise then expo(nil) end abriter(false) if assis then lever() end Pose.off(moi) fermer() end) end)
if ESSAI then ESSAI({ siege = SIEGE, regard = function(x: number, y: number) regard = { x, y } end, assis = ASSIS, reg = function(a: any, v: number) if a then EXP = a end end, aller = function(x: number, y: number, z: number, c: number) placer(x, y, z, c, 0) end, ou = function() return P end, asseoir = function(i: number) asseoir(SIEGES[i]) end, lever = lever, lancer = lancer, arreter = arreter, entrer = function() table.insert(demandes, "entrer") end, sortir = function() table.insert(demandes, "sortir") end, etat = function() return etat, film, prets, #OBJ, assis, ici, PLEIN end, choisir = function(i: number) choix = i end, call = call, monde = monde, salle = salle, sieges = SIEGES, pause = function(o: boolean) pause = o ordre("pause " .. (if o then 1 else 0)) end, films = function() return films end, titre = titre, voyage = function(x: number, y: number, z: number) voyage = { x, y, z } end }) end
