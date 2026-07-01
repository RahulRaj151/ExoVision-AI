import React, { useEffect, useState } from "react";
import { useParams, useSearchParams, Link } from "react-router-dom";
import { apiService, type PredictionResult, type PlotDataResponse, type HistoryItem } from "../services/api";
import { PredictionSkeleton } from "../components/dashboard/PredictionSkeleton";
import { ConfidenceGauge } from "../components/dashboard/ConfidenceGauge";
import { LightCurvePlot } from "../components/dashboard/LightCurvePlot";
import { TransitParameters } from "../components/dashboard/TransitParameters";
import { GlassCard } from "../components/shared/GlassCard";
import { AlertCircle, ArrowLeft, Download, RefreshCw, Star } from "lucide-react";

export const PredictionResults: React.FC = () => {
  const { fileId } = useParams<{ fileId: string }>();
  const [searchParams] = useSearchParams();
  
  const threshold = parseFloat(searchParams.get("threshold") || "0.5");

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [plotData, setPlotData] = useState<PlotDataResponse | null>(null);
  const [historyItem, setHistoryItem] = useState<HistoryItem | null>(null);

  const fetchResults = async () => {
    if (!fileId) return;
    setIsLoading(true);
    setError(null);

    try {
      // 1. Run predictions (mock neural net inference)
      const predRes = await apiService.predictTransit(fileId, threshold);
      setPrediction(predRes);

      // 2. Fetch Plot points
      const plotRes = await apiService.getPlotData(fileId);
      setPlotData(plotRes);

      // 3. Fetch history metadata
      const histRes = await apiService.getHistoryItem(fileId);
      setHistoryItem(histRes);
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Failed to process exoplanet transit detection pipeline.";
      setError(msg);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchResults();
  }, [fileId, threshold]);

  const handleExportData = () => {
    if (!prediction || !historyItem) return;
    
    // Prepare JSON file to download
    const reportData = {
      reportId: fileId,
      filename: historyItem.filename,
      generatedAt: new Date().toISOString(),
      summaryStats: historyItem.summary,
      prediction: prediction
    };

    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(reportData, null, 2));
    const downloadAnchor = document.createElement('a');
    downloadAnchor.setAttribute("href", dataStr);
    downloadAnchor.setAttribute("download", `ExoVision_Report_${historyItem.filename.split('.')[0]}.json`);
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
  };

  if (isLoading) {
    return (
      <div className="max-w-6xl mx-auto px-6 py-12 space-y-8">
        <div className="flex items-center gap-3">
          <ArrowLeft className="w-5 h-5 text-slate-500" />
          <div className="h-6 bg-space-850 rounded w-48 animate-pulse" />
        </div>
        <PredictionSkeleton />
      </div>
    );
  }

  if (error || !prediction || !plotData || !historyItem) {
    return (
      <div className="max-w-xl mx-auto px-6 py-20 text-center space-y-6">
        <div className="p-4 bg-accent-pink/10 rounded-full w-16 h-16 flex items-center justify-center mx-auto border border-accent-pink/20">
          <AlertCircle className="w-8 h-8 text-accent-pink" />
        </div>
        <h2 className="text-2xl font-bold text-slate-200">Analysis Pipeline Failed</h2>
        <p className="text-slate-400 text-xs leading-relaxed max-w-sm mx-auto">
          {error || "An unexpected error occurred while processing transit candidate curves."}
        </p>
        <div className="flex gap-4 justify-center pt-4">
          <Link
            to="/dashboard"
            className="px-6 py-2.5 bg-white/5 border border-white/10 rounded-xl text-xs font-semibold hover:bg-white/10"
          >
            Go Back
          </Link>
          <button
            onClick={fetchResults}
            className="px-6 py-2.5 bg-gradient-to-r from-accent-cyan to-accent-teal text-space-950 font-bold rounded-xl text-xs shadow-[0_0_15px_rgba(0,240,255,0.25)] flex items-center gap-2 hover:opacity-90"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Retry Search</span>
          </button>
        </div>
      </div>
    );
  }

  // Choose alert styling depending on decision label
  const getBannerDetails = () => {
    switch (prediction.label) {
      case "CONFIRMED_PLANET":
        return {
          glow: "border-accent-cyan/20 bg-accent-cyan/5",
          title: "Confirmed Planet Discovered",
          text: "ExoVision neural model detected a clean periodic transit shape. Calculated parameters match Keplerian Kepler/TESS standards.",
          badgeColor: "text-accent-cyan bg-accent-cyan/10",
        };
      case "CANDIDATE":
        return {
          glow: "border-accent-purple/20 bg-accent-purple/5",
          title: "Planet Candidate Identified",
          text: "The signal features typical exoplanet characteristics, but has marginal signal-to-noise strength. Stellar spot activity may interfere.",
          badgeColor: "text-accent-purple bg-accent-purple/10",
        };
      case "FALSE_POSITIVE":
      default:
        return {
          glow: "border-accent-pink/20 bg-accent-pink/5",
          title: "False Positive Detected",
          text: "Signal depth, shape, or period harmonics strongly match eclipsing binary stellar structures rather than sub-stellar transits.",
          badgeColor: "text-accent-pink bg-accent-pink/10",
        };
    }
  };

  const banner = getBannerDetails();

  return (
    <div className="max-w-6xl mx-auto px-6 py-12 space-y-8">
      {/* Back link and controls */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-white/5 pb-4">
        <Link
          to="/dashboard"
          className="flex items-center gap-2 text-xs font-semibold text-slate-400 hover:text-slate-200 transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Return to Dashboard</span>
        </Link>
        
        <div className="flex items-center gap-3 w-full sm:w-auto">
          <button
            onClick={fetchResults}
            className="flex-1 sm:flex-initial px-4 py-2 border border-white/10 rounded-xl text-xs font-semibold text-slate-400 hover:text-slate-200 hover:bg-white/5 transition-all flex items-center justify-center gap-2"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Re-analyze</span>
          </button>
          
          <button
            onClick={handleExportData}
            className="flex-1 sm:flex-initial px-4 py-2 bg-gradient-to-r from-accent-cyan to-accent-teal text-space-950 font-bold rounded-xl text-xs shadow-[0_0_15px_rgba(0,240,255,0.2)] hover:opacity-90 hover:scale-[1.02] active:scale-[0.98] transition-all flex items-center justify-center gap-2"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export telemetry JSON</span>
          </button>
        </div>
      </div>

      {/* Decision Summary Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Banner Card */}
        <GlassCard className={`lg:col-span-2 border ${banner.glow} flex flex-col justify-between p-8`}>
          <div className="space-y-4">
            <div className="flex items-center gap-2">
              <Star className="w-5 h-5 text-accent-cyan animate-pulse" />
              <h2 className="text-xl sm:text-2xl font-extrabold text-white tracking-tight">
                {banner.title}
              </h2>
            </div>
            <p className="text-slate-400 text-xs sm:text-sm leading-relaxed">
              {banner.text}
            </p>
          </div>

          <div className="grid grid-cols-2 gap-4 mt-8 border-t border-white/5 pt-4 text-xs font-mono">
            <div>
              <span className="text-slate-500 block">Observation Target</span>
              <span className="text-slate-300 font-bold max-w-[150px] truncate block">
                {historyItem.filename}
              </span>
            </div>
            <div>
              <span className="text-slate-500 block">Transit Signal Strength (SNR)</span>
              <span className="text-slate-300 font-bold">{prediction.snr.toFixed(2)}</span>
            </div>
          </div>
        </GlassCard>

        {/* Circular Gauge */}
        <ConfidenceGauge confidence={prediction.confidence} label={prediction.label} />
      </div>

      {/* Interactive Light Curve Plot */}
      <LightCurvePlot
        rawData={plotData.raw}
        detrendedData={plotData.detrended}
        foldedData={plotData.folded}
        modelFitData={plotData.model_fit}
        filename={historyItem.filename}
      />

      {/* Transit Parameters Block */}
      <TransitParameters
        period={prediction.orbital_period_days}
        depth={prediction.transit_depth_ppm}
        duration={prediction.transit_duration_hours}
        snr={prediction.snr}
        fitParams={prediction.transit_fit_params}
      />
    </div>
  );
};
