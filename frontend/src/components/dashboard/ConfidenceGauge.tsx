import React from "react";
import { motion } from "framer-motion";

interface ConfidenceGaugeProps {
  confidence: number;
  label: string;
}

export const ConfidenceGauge: React.FC<ConfidenceGaugeProps> = ({ confidence, label }) => {
  const percentage = Math.round(confidence * 100);
  
  // Choose colors based on exoplanet verification classification label
  const getColorScheme = () => {
    switch (label) {
      case "CONFIRMED_PLANET":
        return {
          stroke: "stroke-accent-cyan",
          glow: "rgba(0, 240, 255, 0.4)",
          bg: "bg-accent-cyan/10 text-accent-cyan",
          displayText: "Confirmed Planet",
          desc: "Excellent matching transit profile",
        };
      case "CANDIDATE":
        return {
          stroke: "stroke-accent-purple",
          glow: "rgba(155, 93, 229, 0.4)",
          bg: "bg-accent-purple/10 text-accent-purple",
          displayText: "Candidate Signal",
          desc: "Requires further multi-sector validation",
        };
      case "FALSE_POSITIVE":
      default:
        return {
          stroke: "stroke-accent-pink",
          glow: "rgba(241, 91, 181, 0.4)",
          bg: "bg-accent-pink/10 text-accent-pink",
          displayText: "False Positive",
          desc: "Likely eclipsing binary or stellar noise",
        };
    }
  };

  const scheme = getColorScheme();
  
  // SVG Circle geometry configs
  const radius = 60;
  const strokeWidth = 10;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (confidence * circumference);

  return (
    <div className="flex flex-col items-center text-center p-6 bg-space-950/30 rounded-2xl border border-white/5 backdrop-blur-md">
      <h4 className="text-xs uppercase tracking-wider text-slate-400 font-mono mb-4">
        Neural Net Decision
      </h4>

      <div className="relative w-36 h-36 flex items-center justify-center">
        {/* Animated Glow Circle */}
        <svg className="absolute w-full h-full transform -rotate-90" viewBox="0 0 140 140">
          <circle
            cx="70"
            cy="70"
            r={radius}
            className="stroke-space-800"
            strokeWidth={strokeWidth}
            fill="transparent"
          />
          <motion.circle
            cx="70"
            cy="70"
            r={radius}
            className={scheme.stroke}
            strokeWidth={strokeWidth}
            fill="transparent"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 1.5, ease: "easeOut" }}
            style={{
              strokeLinecap: "round",
              filter: `drop-shadow(0px 0px 6px ${scheme.glow})`,
            }}
          />
        </svg>

        {/* Core Value */}
        <div className="z-10 flex flex-col items-center">
          <span className="text-3xl font-extrabold text-white font-mono tracking-tighter">
            {percentage}%
          </span>
          <span className="text-[10px] text-slate-400 uppercase tracking-widest font-mono">
            Confidence
          </span>
        </div>
      </div>

      <div className={`mt-5 px-3 py-1 rounded-full text-xs font-semibold uppercase tracking-wider ${scheme.bg}`}>
        {scheme.displayText}
      </div>

      <p className="mt-2 text-xs text-slate-400 max-w-[200px]">
        {scheme.desc}
      </p>
    </div>
  );
};
