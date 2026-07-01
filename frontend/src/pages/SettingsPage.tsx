import React, { useState, useEffect } from "react";
import { GlassCard } from "../components/shared/GlassCard";
import { Server, Sliders, Sparkles, Trash2, CheckCircle2 } from "lucide-react";
import { apiService } from "../services/api";

export const SettingsPage: React.FC = () => {
  const [apiUrl, setApiUrl] = useState("http://localhost:8000/api/v1");
  const [latency, setLatency] = useState(1.5);
  const [starDensity, setStarDensity] = useState("medium");
  const [savedMsg, setSavedMsg] = useState(false);

  useEffect(() => {
    // Load config from localStorage if available
    const savedUrl = localStorage.getItem("exovision_api_url");
    if (savedUrl) setApiUrl(savedUrl);

    const savedLatency = localStorage.getItem("exovision_mock_latency");
    if (savedLatency) setLatency(parseFloat(savedLatency));

    const savedDensity = localStorage.getItem("exovision_star_density");
    if (savedDensity) setStarDensity(savedDensity);
  }, []);

  const handleSave = () => {
    localStorage.setItem("exovision_api_url", apiUrl);
    localStorage.setItem("exovision_mock_latency", latency.toString());
    localStorage.setItem("exovision_star_density", starDensity);
    
    setSavedMsg(true);
    setTimeout(() => setSavedMsg(false), 3000);
  };

  const handleWipeHistory = async () => {
    if (!window.confirm("CRITICAL WARNING: This will permanently wipe all uploaded light curves and exoplanet prediction records. Continue?")) return;
    try {
      await apiService.clearHistory();
      alert("Telemetry database wiped successfully.");
    } catch (e) {
      console.error(e);
      alert("Failed to wipe data.");
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-6 py-12 space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight">System Settings</h1>
        <p className="text-slate-400 text-xs mt-1">
          Adjust pipeline endpoints, UI animations, and prediction simulations.
        </p>
      </div>

      <div className="space-y-6">
        {/* Backend Endpoint Settings */}
        <GlassCard className="border-white/5 bg-space-950/20 p-6 space-y-4">
          <div className="flex items-center gap-2 border-b border-white/10 pb-3">
            <Server className="w-4 h-4 text-accent-cyan" />
            <h3 className="font-semibold text-slate-200 text-sm">Telemetry Server API</h3>
          </div>
          
          <div className="space-y-2">
            <label className="text-xs text-slate-400 font-mono block">FastAPI Base Address</label>
            <input
              type="text"
              value={apiUrl}
              onChange={(e) => setApiUrl(e.target.value)}
              className="w-full px-4 py-2 bg-space-950/50 border border-white/10 rounded-xl text-sm focus:outline-none focus:border-accent-cyan font-mono text-slate-200"
            />
            <p className="text-[10px] text-slate-500">
              Address pointing to your python microservice backend. Changes require browser reload.
            </p>
          </div>
        </GlassCard>

        {/* Prediction Simulator Settings */}
        <GlassCard className="border-white/5 bg-space-950/20 p-6 space-y-4">
          <div className="flex items-center gap-2 border-b border-white/10 pb-3">
            <Sliders className="w-4 h-4 text-accent-purple" />
            <h3 className="font-semibold text-slate-200 text-sm">Inference Service Simulation</h3>
          </div>

          <div className="space-y-4">
            <div className="space-y-2">
              <div className="flex justify-between text-xs font-mono">
                <span className="text-slate-400">Mock Model Latency Delay</span>
                <span className="text-accent-purple font-bold">{latency.toFixed(1)} seconds</span>
              </div>
              <input
                type="range"
                min="0"
                max="5"
                step="0.5"
                value={latency}
                onChange={(e) => setLatency(parseFloat(e.target.value))}
                className="w-full h-1 bg-space-950 rounded-lg appearance-none cursor-pointer accent-accent-purple"
              />
              <p className="text-[10px] text-slate-500 leading-normal">
                Simulates inference computation time (network lag/GPU processing) to demonstrate loader skeletons.
              </p>
            </div>
          </div>
        </GlassCard>

        {/* Cosmetics Settings */}
        <GlassCard className="border-white/5 bg-space-950/20 p-6 space-y-4">
          <div className="flex items-center gap-2 border-b border-white/10 pb-3">
            <Sparkles className="w-4 h-4 text-accent-teal" />
            <h3 className="font-semibold text-slate-200 text-sm">Canvas Starry Animation</h3>
          </div>

          <div className="space-y-2">
            <label className="text-xs text-slate-400 font-mono block">Particle Star Density</label>
            <div className="grid grid-cols-3 gap-3">
              {["low", "medium", "high"].map((density) => (
                <button
                  key={density}
                  onClick={() => setStarDensity(density)}
                  className={`py-2 px-4 rounded-xl text-xs font-medium border uppercase tracking-wider transition-all duration-200 ${
                    starDensity === density
                      ? "border-accent-teal/30 bg-accent-teal/10 text-accent-teal font-semibold"
                      : "border-white/5 bg-space-950/30 text-slate-400 hover:text-slate-200"
                  }`}
                >
                  {density}
                </button>
              ))}
            </div>
            <p className="text-[10px] text-slate-500">
              Lowers CPU drawing load for high-density monitors or low-spec devices.
            </p>
          </div>
        </GlassCard>

        {/* Database cleanup */}
        <GlassCard className="border-accent-pink/10 bg-accent-pink/5 p-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="space-y-1">
            <h4 className="font-semibold text-accent-pink text-sm flex items-center gap-1.5">
              <Trash2 className="w-4 h-4" />
              <span>Telemetry Data Wipe</span>
            </h4>
            <p className="text-[10px] text-slate-400 leading-relaxed max-w-md">
              Permanently clears the exoplanet search history and removes the saved light curve data files from the backend storage.
            </p>
          </div>
          
          <button
            onClick={handleWipeHistory}
            className="w-full sm:w-auto px-4 py-2 border border-accent-pink/30 hover:bg-accent-pink/10 text-accent-pink font-semibold rounded-xl text-xs transition-colors shrink-0 text-center"
          >
            Clear Data Cache
          </button>
        </GlassCard>

        {/* Save button and feedback */}
        <div className="flex items-center gap-4 pt-4">
          <button
            onClick={handleSave}
            className="px-6 py-2.5 bg-gradient-to-r from-accent-cyan to-accent-teal text-space-950 font-bold rounded-xl text-xs shadow-md hover:scale-[1.02] active:scale-[0.98] transition-all"
          >
            Save Configuration
          </button>
          
          {savedMsg && (
            <div className="flex items-center gap-1.5 text-accent-teal text-xs font-mono animate-fade-in">
              <CheckCircle2 className="w-4 h-4" />
              <span>Configurations saved successfully!</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
