-- Corre en un REAPER PROPIO (-newinst; lo lanza tests/captura.py): music.wav en una pista con Nube Lofi y el preset de
-- tests/out/demo_opts.txt, la ventana del FX abierta y en loop. El fader del master va en -inf: no suena.
local ROOT = debug.getinfo(1, "S").source:match("^@(.*)/[^/]*$")
local OUT = ROOT .. "/out"
local function readl(p) local f = io.open(p); if not f then return nil end local l = f:read("l"); f:close(); return l end
local FX = readl(OUT .. "/fx.txt") or "JS:Nube Lofi/nube_lofi.jsfx"
local PRESET = tonumber(readl(OUT .. "/demo_opts.txt") or "15") or 15
local t0 = reaper.time_precise()
local function setup()
  reaper.Main_OnCommand(40859, 0)
  reaper.SetMediaTrackInfo_Value(reaper.GetMasterTrack(0), "D_VOL", 0)
  reaper.InsertTrackAtIndex(0, false); local tr = reaper.GetTrack(0, 0)
  reaper.GetSetMediaTrackInfo_String(tr, "P_NAME", "Beat", true)
  local item = reaper.AddMediaItemToTrack(tr); local take = reaper.AddTakeToMediaItem(item)
  local s = reaper.PCM_Source_CreateFromFile(ROOT .. "/signals/music.wav")
  reaper.SetMediaItemTake_Source(take, s)
  local len = reaper.GetMediaSourceLength(s)
  reaper.SetMediaItemInfo_Value(item, "D_LENGTH", len)
  local fx = reaper.TrackFX_AddByName(tr, FX, false, -1)
  reaper.TrackFX_SetParam(tr, fx, 22, PRESET)
  reaper.TrackFX_Show(tr, fx, 3)
  reaper.GetSet_LoopTimeRange(true, true, 0, len, false)
  reaper.SetEditCurPos(0, false, false); reaper.GetSetRepeat(1); reaper.OnPlayButton()
  local f = io.open(OUT .. "/ui.txt", "w"); f:write("fx ", fx, "\ndone\n"); f:close()
end
local function loop()
  if reaper.time_precise() - t0 > 3 then setup() return end
  reaper.defer(loop)
end
loop()
