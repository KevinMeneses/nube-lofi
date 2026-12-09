-- Arma una pista por caso (Nube Lofi, Nube Satura 1.0 o claude_radio) y las renderiza todas como stems en UN render.
-- Uso: tests/run.sh (REAPER -newinst, instancia aparte). Escribe tests/out/<caso>.wav y tests/out/log.txt
local ROOT = debug.getinfo(1, "S").source:match("^@(.*)/[^/]*$")
local OUT = ROOT .. "/out"
local function readl(p) local f = io.open(p); if not f then return nil end local l = f:read("l"); f:close(); return l end
local LOFI = readl(OUT .. "/fx.txt") or "JS:Nube Lofi/nube_lofi.jsfx"
local SAT = "JS:Nube Lofi Dev/satura10_ref.jsfx"     -- Nube Satura 1.0 (git), enlazado por run.sh
local RAD = "JS:Claude/claude_radio.jsfx"
local PRESET = 23
local logf = io.open(OUT .. "/log.txt", "w"); logf:write("inicio ", os.date("%H:%M:%S"), "\n")
local function log(...) local t = {} for _, v in ipairs({...}) do t[#t+1] = tostring(v) end logf:write(table.concat(t, " "), "\n") logf:flush() end
local function with(a, b) local r = {} for k, v in pairs(a) do r[k] = v end for k, v in pairs(b or {}) do r[k] = v end return r end

-- Satura 1.0 en modo Radio vieja con la estatica apagada (el ruido es al azar) y sin asimetria (Lofi trae 0)
local SR = {[1] = 2, [4] = 0, [15] = -80}
local LS = {[8] = -80}   -- Lofi sin estatica
-- preset de Lofi -> preset de Satura 1.0 con los mismos valores
local PMAP = {{1, 1}, {2, 2}, {3, 3}, {4, 18}, {6, 19}, {8, 20}, {10, 21}, {12, 22}}

-- {nombre, senal, fx, parametros, frenar = {t_on, t_off}}
local CASES = {
  -- igual que Nube Satura 1.0 (misma cadena)
  {"n_def", "music.wav", LOFI, LS}, {"n_def_ref", "music.wav", SAT, SR},
  {"n_os0", "music.wav", LOFI, with(LS, {[21] = 0})}, {"n_os0_ref", "music.wav", SAT, with(SR, {[22] = 0})},
  {"n_os8", "music.wav", LOFI, with(LS, {[21] = 2, [5] = 3, [6] = 18})}, {"n_os8_ref", "music.wav", SAT, with(SR, {[22] = 2, [2] = 3, [3] = 18})},
  {"n_valv", "music.wav", LOFI, with(LS, {[5] = 2, [7] = 0.3, [1] = 50})}, {"n_valv_ref", "music.wav", SAT, with(SR, {[2] = 2, [4] = 0.3, [11] = 50})},
  {"n_lofi", "music.wav", LOFI, with(LS, {[2] = 20, [3] = 20000, [12] = 8, [13] = 3.25, [14] = -20, [21] = 2})},
  {"n_lofi_ref", "music.wav", SAT, with(SR, {[12] = 20, [13] = 20000, [18] = 8, [19] = 3.25, [20] = -20, [22] = 2})},
  {"n_delta", "music.wav", LOFI, with(LS, {[22] = 1, [20] = 3})}, {"n_delta_ref", "music.wav", SAT, with(SR, {[23] = 1, [10] = 3})},
  -- igual que claude_radio (Desde 0, Rampa 0, estatica -80), sin oversampling
  {"r_def", "music.wav", LOFI, with(LS, {[21] = 0})},
  {"r_def_ref", "music.wav", RAD, {[1] = 0, [2] = 0, [3] = 450, [4] = 3200, [5] = 4, [6] = 6, [7] = -80, [8] = 12, [9] = 30, [10] = 0, [11] = 0, [12] = 1, [13] = -80, [14] = 3000}},
  -- estatica: mismo nivel que Satura 1.0 (al azar: se compara el RMS)
  {"stat", "silence.wav", LOFI, {}}, {"stat_ref", "silence.wav", SAT, {[1] = 2, [4] = 0}},
  -- cantidad 0 = senal original (retrasada 24 con oversampling), con todo prendido
  {"null_amt0", "music.wav", LOFI, {[1] = 0, [10] = 20, [16] = -20, [12] = 8, [13] = 4, [14] = -10}},
  {"lat_os", "burst.wav", LOFI, {[2] = 20, [3] = 20000, [4] = 0, [6] = 0, [8] = -80, [9] = 0, [11] = 100}},
  {"lat_off", "burst.wav", LOFI, {[2] = 20, [3] = 20000, [4] = 0, [6] = 0, [8] = -80, [9] = 0, [11] = 100, [21] = 0}},
  -- afinacion: tono de 1 kHz sin banda ni empuje
  {"wow20", "s1000_m20.wav", LOFI, {[2] = 20, [3] = 20000, [4] = 0, [6] = 0, [8] = -80, [9] = 0, [10] = 20, [11] = 100, [21] = 0}},
  {"vai12", "s1000_m20.wav", LOFI, {[2] = 20, [3] = 20000, [4] = 0, [6] = 0, [8] = -80, [9] = 12, [11] = 100, [21] = 0}},
  -- vinilo sobre silencio, sin banda ni estatica
  {"vin30", "silence.wav", LOFI, {[2] = 20, [3] = 20000, [4] = 0, [6] = 0, [8] = -80, [9] = 0, [16] = -30, [17] = 6, [21] = 0}},
  {"vin_off", "silence.wav", LOFI, {[2] = 20, [3] = 20000, [4] = 0, [6] = 0, [8] = -80, [9] = 0, [21] = 0}},
  -- frenar cinta (cantidad 0: el resto no toca la senal) prendido de 1.0 a 3.5 s, tiempo 1.5 s
  {"frenar", "s1000_m20.wav", LOFI, {[1] = 0, [19] = 1.5, [21] = 0}, frenar = {1.0, 3.5}},
}
for p = 1, 17 do CASES[#CASES + 1] = {"preset" .. p, "music.wav", LOFI, {[PRESET] = p}} end
for _, m in ipairs(PMAP) do
  CASES[#CASES + 1] = {"np" .. m[1], "music.wav", LOFI, {[PRESET] = m[1], [8] = -80}}
  CASES[#CASES + 1] = {"np" .. m[1] .. "_ref", "music.wav", SAT, {[24] = m[2], [15] = -80}}
end

reaper.Main_OnCommand(40859, 0) -- nueva pestana
reaper.GetSetProjectInfo(0, "PROJECT_SRATE", 48000, true)
reaper.GetSetProjectInfo(0, "PROJECT_SRATE_USE", 1, true)
local of = io.open(OUT .. "/only.txt"); local only = of and of:read("l") or nil; if of then of:close() end

-- cada caso sale por su par de canales de un master de 64 (32 casos por render): pocos renders para muchos casos
local master = reaper.GetMasterTrack(0)
reaper.SetMediaTrackInfo_Value(master, "I_NCHAN", 64)
local mapf = io.open(OUT .. "/map.txt", "w")
os.execute('rm -f "' .. OUT .. '"/lote*.wav')
local function render(lote)
  reaper.GetSetProjectInfo(0, "RENDER_SETTINGS", 0, true)
  reaper.GetSetProjectInfo(0, "RENDER_BOUNDSFLAG", 1, true)
  reaper.GetSetProjectInfo(0, "RENDER_SRATE", 48000, true)
  reaper.GetSetProjectInfo(0, "RENDER_CHANNELS", 64, true)
  reaper.GetSetProjectInfo(0, "RENDER_TAILFLAG", 0, true)
  reaper.GetSetProjectInfo_String(0, "RENDER_FORMAT", "ZXZhdyAAAQ==", true)   -- wav float 32 (sin recorte en 0 dBFS)
  reaper.GetSetProjectInfo_String(0, "RENDER_FILE", OUT, true)
  reaper.GetSetProjectInfo_String(0, "RENDER_PATTERN", "lote" .. lote, true)
  local t0 = reaper.time_precise()
  reaper.Main_OnCommand(42230, 0)
  log("render lote", lote, string.format("%.1f s", reaper.time_precise() - t0))
  while reaper.CountTracks(0) > 0 do reaper.DeleteTrack(reaper.GetTrack(0, 0)) end
end

local n, lote, total = 0, 1, 0
for _, c in ipairs(CASES) do
  local name, src, fxn, params = c[1], c[2], c[3], c[4]
  local sel = not only
  if only then for pat in only:gmatch("[^,]+") do if name:find(pat) then sel = true end end end
  if sel then
    reaper.InsertTrackAtIndex(n, false); local tr = reaper.GetTrack(0, n)
    reaper.GetSetMediaTrackInfo_String(tr, "P_NAME", name, true)
    reaper.SetMediaTrackInfo_Value(tr, "C_MAINSEND_OFFS", 2 * n)
    mapf:write(name, " ", lote, " ", 2 * n, "\n"); mapf:flush()
    local item = reaper.AddMediaItemToTrack(tr); local take = reaper.AddTakeToMediaItem(item)
    local s = reaper.PCM_Source_CreateFromFile(ROOT .. "/signals/" .. src)
    reaper.SetMediaItemTake_Source(take, s)
    reaper.SetMediaItemInfo_Value(item, "D_POSITION", 0)
    reaper.SetMediaItemInfo_Value(item, "D_LENGTH", math.min(reaper.GetMediaSourceLength(s), 30))
    reaper.SetMediaItemInfo_Value(item, "D_FADEINLEN", 0); reaper.SetMediaItemInfo_Value(item, "D_FADEOUTLEN", 0)
    local fx = reaper.TrackFX_AddByName(tr, fxn, false, -1)
    if fx < 0 then log("ERROR no cargo", fxn, "en", name) else
      local pk = fxn == LOFI and PRESET or (fxn == SAT and 24 or nil)
      if pk and params[pk] then reaper.TrackFX_SetParam(tr, fx, pk - 1, params[pk]) end
      for k, v in pairs(params) do if k ~= pk then reaper.TrackFX_SetParam(tr, fx, k - 1, v) end end
      if c.frenar then
        local env = reaper.GetFXEnvelope(tr, fx, 17, true)
        reaper.InsertEnvelopePoint(env, 0, 0, 1, 0, false, true)
        reaper.InsertEnvelopePoint(env, c.frenar[1], 1, 1, 0, false, true)
        reaper.InsertEnvelopePoint(env, c.frenar[2], 0, 1, 0, false, true)
        reaper.Envelope_SortPoints(env)
      end
      local vals = {}
      for k = 1, reaper.TrackFX_GetNumParams(tr, fx) - 2 do vals[#vals + 1] = string.format("%d=%g", k, (reaper.TrackFX_GetParam(tr, fx, k - 1))) end
      log("caso", name, table.concat(vals, " "))
    end
    n = n + 1; total = total + 1
    if n == 32 then render(lote); n = 0; lote = lote + 1 end
  end
end
if n > 0 then render(lote) end
mapf:close()
log("casos", total)
log("fin", os.date("%H:%M:%S")); log("done")
logf:close()
