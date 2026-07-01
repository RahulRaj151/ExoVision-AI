import React, { useEffect, useRef, useState } from "react";
import Plotly from "plotly.js-dist-min";
import { GlassCard } from "../shared/GlassCard";
import { ZoomIn, Activity } from "lucide-react";

interface PlotSeries {
  x: number[];
  y: number[];
}

interface LightCurvePlotProps {
  rawData: PlotSeries;
  detrendedData: PlotSeries;
  foldedData: PlotSeries;
  modelFitData: PlotSeries;
  filename: string;
}

export const LightCurvePlot: React.FC<LightCurvePlotProps> = ({
  rawData,
  detrendedData,
  foldedData,
  modelFitData,
  filename,
}) => {
  const plotRef = useRef<HTMLDivElement | null>(null);
  const [activeTab, setActiveTab] = useState<"raw" | "detrended" | "folded">("raw");

  useEffect(() => {
    if (!plotRef.current) return;

    let data: any[] = [];
    let layout: any = {};

    // Common styling configs
    const commonLayout = {
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "rgba(5, 5, 21, 0.4)",
      font: {
        family: "Outfit, Inter, sans-serif",
        color: "#94a3b8",
        size: 11,
      },
      margin: { l: 60, r: 20, t: 30, b: 50 },
      hovermode: "closest",
      showlegend: true,
      legend: {
        x: 0,
        y: 1.15,
        orientation: "h",
        font: { color: "#cbd5e1" },
      },
      xaxis: {
        gridcolor: "rgba(255,255,255,0.05)",
        linecolor: "rgba(255,255,255,0.1)",
        zerolinecolor: "rgba(255,255,255,0.1)",
        title: { text: "Time (BJD - 2454833)", font: { size: 12, color: "#94a3b8" } },
      },
      yaxis: {
        gridcolor: "rgba(255,255,255,0.05)",
        linecolor: "rgba(255,255,255,0.1)",
        zerolinecolor: "rgba(255,255,255,0.1)",
        tickformat: ".4f",
        title: { text: "Relative Flux", font: { size: 12, color: "#94a3b8" } },
      },
    };

    if (activeTab === "raw") {
      data = [
        {
          x: rawData.x,
          y: rawData.y,
          mode: "markers",
          type: "scatter",
          name: "Raw SAP Flux",
          marker: {
            color: "rgba(99, 102, 241, 0.6)", // Indigo
            size: 4,
          },
        },
      ];
      layout = {
        ...commonLayout,
        yaxis: {
          ...commonLayout.yaxis,
          title: { text: "Raw Flux (e-/s)", font: { size: 12, color: "#94a3b8" } },
        },
      };
    } else if (activeTab === "detrended") {
      data = [
        {
          x: detrendedData.x,
          y: detrendedData.y,
          mode: "markers",
          type: "scatter",
          name: "Detrended PDCSAP Flux",
          marker: {
            color: "rgba(0, 240, 255, 0.6)", // Cyan glow
            size: 4,
          },
        },
      ];
      layout = {
        ...commonLayout,
        yaxis: {
          ...commonLayout.yaxis,
          title: { text: "Normalized Relative Flux", font: { size: 12, color: "#94a3b8" } },
        },
      };
    } else if (activeTab === "folded") {
      data = [
        {
          x: foldedData.x,
          y: foldedData.y,
          mode: "markers",
          type: "scatter",
          name: "Folded Observations",
          marker: {
            color: "rgba(155, 93, 229, 0.4)", // Purple
            size: 4,
          },
        },
        {
          x: modelFitData.x,
          y: modelFitData.y,
          mode: "lines",
          type: "scatter",
          name: "ExoVision Transit Fit",
          line: {
            color: "#00f0ff", // Bright neon cyan line
            width: 2.5,
          },
        },
      ];
      layout = {
        ...commonLayout,
        xaxis: {
          ...commonLayout.xaxis,
          title: { text: "Orbital Phase (Normalized)", font: { size: 12, color: "#94a3b8" } },
        },
        yaxis: {
          ...commonLayout.yaxis,
          title: { text: "Folded Relative Flux", font: { size: 12, color: "#94a3b8" } },
        },
      };
    }

    const config = {
      responsive: true,
      displaylogo: false,
      modeBarButtonsToRemove: [
        "select2d",
        "lasso2d",
        "autoScale2d",
        "toggleSpikelines",
        "hoverClosestCartesian",
        "hoverCompareCartesian",
      ],
    };

    Plotly.newPlot(plotRef.current, data, layout, config);

    // Cleanup and handle window resizing
    const handleResize = () => {
      if (plotRef.current) {
        Plotly.Plots.resize(plotRef.current);
      }
    };
    window.addEventListener("resize", handleResize);

    return () => {
      window.removeEventListener("resize", handleResize);
      if (plotRef.current) {
        Plotly.purge(plotRef.current);
      }
    };
  }, [activeTab, rawData, detrendedData, foldedData, modelFitData]);

  return (
    <GlassCard className="w-full overflow-hidden p-0 border-white/5 bg-space-900/40">
      {/* Chart Header Controls */}
      <div className="flex flex-col sm:flex-row items-center justify-between border-b border-white/10 px-6 py-4 gap-3 bg-space-950/40 backdrop-blur-sm">
        <div className="flex items-center gap-2">
          <Activity className="w-5 h-5 text-accent-cyan" />
          <div>
            <h3 className="font-semibold text-slate-200 text-sm sm:text-base">
              Astronomical Light Curve Plotter
            </h3>
            <p className="text-slate-500 text-xs font-mono truncate max-w-[200px] sm:max-w-xs">
              File: {filename}
            </p>
          </div>
        </div>

        {/* Tab Buttons */}
        <div className="flex p-1 bg-space-950 rounded-xl border border-white/5 self-stretch sm:self-auto justify-between sm:justify-start">
          {(["raw", "detrended", "folded"] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-4 py-1.5 rounded-lg text-xs font-medium uppercase tracking-wider transition-all duration-200 ${
                activeTab === tab
                  ? "bg-white/10 text-accent-cyan border border-white/10 shadow-sm"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              {tab === "raw" ? "Raw SAP" : tab === "detrended" ? "Detrended" : "Phase Folded"}
            </button>
          ))}
        </div>
      </div>

      {/* Plot Area */}
      <div className="p-4 relative">
        <div ref={plotRef} className="w-full h-[400px] min-h-[350px]" />
        
        {/* Graph Tips Overlay */}
        <div className="absolute bottom-6 right-6 pointer-events-none flex items-center gap-1.5 bg-space-950/80 backdrop-blur-md px-3 py-1 rounded-full text-[10px] text-slate-400 border border-white/5">
          <ZoomIn className="w-3.5 h-3.5 text-accent-cyan" />
          <span>Click & drag to zoom. Double-click to reset.</span>
        </div>
      </div>
    </GlassCard>
  );
};
