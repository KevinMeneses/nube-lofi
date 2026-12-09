-- Corre en un REAPER PROPIO (-newinst; lo lanza tests/captura.py): music.wav en una pista con Nube Lofi y el preset de
-- tests/out/demo_opts.txt, la ventana del FX abierta y en loop. El fader del master va en -inf: no suena.
local ROOT = debug.getinfo(1, "S").source:match("^@(.*)/[^/]*$")
local OUT = ROOT .. "/out"
local function readl(p) local f = io.open(p); if not f then return nil end local l = f:read("l"); f:close(); return l end
local FX = readl(OUT .. "/fx.txt") or "JS:Nube Lofi/nube_lofi.jsfx"
local PRESET = tonumber(readl(OUT .. "/demo_opts.txt") or "15") or 15
local t0 = reaper.time_precise()
local tr, fx
local function setup()
  reaper.Main_OnCommand(40859, 0)
  reaper.SetMediaTrackInfo_Value(reaper.GetMasterTrack(0), "D_VOL", 0)
  reaper.InsertTrackAtIndex(0, false); tr = reaper.GetTrack(0, 0)
  reaper.GetSetMediaTrackInfo_String(tr, "P_NAME", "Beat", true)
  local item = reaper.AddMediaItemToTrack(tr); local take = reaper.AddTakeToMediaItem(item)
  local s = reaper.PCM_Source_CreateFromFile(ROOT .. "/signals/music.wav")
  reaper.SetMediaItemTake_Source(take, s)
  local len = reaper.GetMediaSourceLength(s)
  reaper.SetMediaItemInfo_Value(item, "D_LENGTH", len)
  fx = reaper.TrackFX_AddByName(tr, FX, false, -1)
  if PRESET > 0 then reaper.TrackFX_SetParam(tr, fx, 22, PRESET) end
  reaper.TrackFX_Show(tr, fx, 3)
  reaper.GetSet_LoopTimeRange(true, true, 0, len, false)
  reaper.SetEditCurPos(0, false, false); reaper.GetSetRepeat(1); reaper.OnPlayButton()
  local f = io.open(OUT .. "/ui.txt", "w"); f:write("fx ", fx, "\ndone\n"); f:close()
end
-- pedidos de tests/ui.py: tests/out/cmd.txt = "N dump" (parametros -> dump.txt con "seq N") o "N set slider valor"
local ready, last = false, -1
local function loop()
  if not ready then
    if reaper.time_precise() - t0 > 3 then ready = true; setup() end
    reaper.defer(loop); return
  end
  local c = io.open(OUT .. "/cmd.txt")
  if c then
    local line = c:read("l") or ""; c:close()
    local n, what, a, b = line:match("^(%d+) (%S+) ?(%S*) ?(%S*)")
    n = tonumber(n)
    if n and n ~= last and tr then
      last = n
      if what == "set" then reaper.TrackFX_SetParam(tr, fx, tonumber(a) - 1, tonumber(b)) end
      local t = {}
      for p = 0, reaper.TrackFX_GetNumParams(tr, fx) - 1 do t[#t + 1] = string.format("%d %.6g", p + 1, (reaper.TrackFX_GetParam(tr, fx, p))) end
      local d = io.open(OUT .. "/dump.tmp", "w"); d:write(table.concat(t, "\n"), "\nseq ", n, "\n"); d:close()
      os.rename(OUT .. "/dump.tmp", OUT .. "/dump.txt")
    end
  end
  reaper.defer(loop)
end
loop()
