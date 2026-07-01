import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { GlassCard } from "../components/shared/GlassCard";
import { DragDropUpload } from "../components/dashboard/DragDropUpload";
import { apiService, type UploadResponse } from "../services/api";
import { Sliders, Play, AlertCircle, FileSpreadsheet, FileJson } from "lucide-react";
import { formatNumber } from "../services/utils";

export const UploadDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadError, setUploadError] = useState<string | null>(null);
  
  const [uploadData, setUploadData] = useState<UploadResponse | null>(null);
  const [threshold, setThreshold] = useState(0.5);

  const handleFileSelect = async (file: File) => {
    setIsUploading(true);
    setUploadProgress(0);
    setUploadError(null);
    setUploadData(null);

    try {
      const response = await apiService.uploadFile(file, (progress) => {
        setUploadProgress(progress);
      });
      setUploadData(response);
    } catch (error: any) {
      const msg = error.response?.data?.detail || "Failed to parse light curve data structure. Check headers.";
      setUploadError(msg);
    } finally {
      setIsUploading(false);
    }
  };

  const handleRunInference = () => {
    if (!uploadData) return;
    // Redirect to prediction results screen where actual model runs
    navigate(`/dashboard/results/${uploadData.file_id}?threshold=${threshold}`);
  };

  return (
    <div className="max-w-4xl mx-auto px-6 py-12 space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight">Telemetry Analyzer</h1>
        <p className="text-slate-400 text-xs mt-1">
          Upload astronomical observation files to scan for periodic dip signatures.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Left Side: Upload Zone */}
        <div className="md:col-span-2 space-y-6">
          <DragDropUpload
            onFileSelect={handleFileSelect}
            isUploading={isUploading}
            uploadProgress={uploadProgress}
            errorMsg={uploadError}
          />

          {uploadData && (
            <GlassCard className="border-white/5 bg-space-950/20 p-5 space-y-4">
              <div className="flex items-center gap-3">
                {uploadData.filename.endsWith(".json") ? (
                  <FileJson className="w-5 h-5 text-accent-cyan" />
                ) : (
                  <FileSpreadsheet className="w-5 h-5 text-accent-teal" />
                )}
                <div>
                  <h4 className="font-semibold text-slate-200 text-sm">File Parsing Metadata</h4>
                  <p className="text-[10px] text-slate-500 font-mono truncate max-w-xs sm:max-w-md">
                    ID: {uploadData.file_id}
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4 border-t border-white/5 pt-4 text-xs font-mono">
                <div>
                  <span className="text-slate-500 block">Observations</span>
                  <span className="text-slate-200 font-bold">
                    {uploadData.summary.observations_count.toLocaleString()} points
                  </span>
                </div>
                <div>
                  <span className="text-slate-500 block">Observation Span</span>
                  <span className="text-slate-200 font-bold">
                    {formatNumber(uploadData.summary.duration_days, 2)} days
                  </span>
                </div>
                <div>
                  <span className="text-slate-500 block">Stellar Brightness (Mean)</span>
                  <span className="text-slate-200 font-bold">
                    {formatNumber(uploadData.summary.mean_flux, 1)} e-/s
                  </span>
                </div>
                <div>
                  <span className="text-slate-500 block">Root-Mean-Square Noise</span>
                  <span className="text-slate-200 font-bold">
                    {formatNumber(uploadData.summary.std_dev_flux, 4)}
                  </span>
                </div>
              </div>
            </GlassCard>
          )}
        </div>

        {/* Right Side: Options Config */}
        <div className="space-y-6">
          <GlassCard className="border-white/5 p-6 h-full flex flex-col justify-between">
            <div className="space-y-6">
              <div className="flex items-center gap-2 border-b border-white/10 pb-3">
                <Sliders className="w-4 h-4 text-accent-cyan" />
                <h3 className="font-semibold text-slate-200 text-sm">Model Constraints</h3>
              </div>

              {/* Slider Component */}
              <div className="space-y-3">
                <div className="flex justify-between text-xs font-mono">
                  <span className="text-slate-400">Confirmation Threshold</span>
                  <span className="text-accent-cyan font-bold">{threshold.toFixed(2)}</span>
                </div>
                <input
                  type="range"
                  min="0.1"
                  max="0.9"
                  step="0.05"
                  value={threshold}
                  onChange={(e) => setThreshold(parseFloat(e.target.value))}
                  className="w-full h-1 bg-space-950 rounded-lg appearance-none cursor-pointer accent-accent-cyan"
                  disabled={isUploading}
                />
                <p className="text-[10px] text-slate-500 leading-normal">
                  Adjust standard sensitivity thresholds for exoplanet validation. Lower values increase planet candidate detection sensitivity.
                </p>
              </div>

              {/* Help tip */}
              <div className="p-3 bg-space-950/40 rounded-xl border border-white/5 flex gap-2">
                <AlertCircle className="w-4 h-4 text-accent-cyan shrink-0" />
                <p className="text-[10px] text-slate-400 leading-normal">
                  Light curve file columns will be mapped automatically matching BJD time and flux columns.
                </p>
              </div>
            </div>

            <button
              onClick={handleRunInference}
              disabled={!uploadData || isUploading}
              className="w-full mt-8 py-3 rounded-2xl bg-gradient-to-r from-accent-cyan to-accent-teal text-space-950 font-bold shadow-[0_0_15px_rgba(0,240,255,0.25)] hover:shadow-[0_0_25px_rgba(0,240,255,0.4)] disabled:opacity-50 disabled:pointer-events-none hover:scale-[1.02] active:scale-[0.98] transition-all flex items-center justify-center gap-2 text-sm"
            >
              <Play className="w-4 h-4 fill-current" />
              <span>Initialize ExoVision Model</span>
            </button>
          </GlassCard>
        </div>
      </div>
    </div>
  );
};
