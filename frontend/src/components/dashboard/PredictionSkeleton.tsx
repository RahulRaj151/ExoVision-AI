import React from "react";
import { GlassCard } from "../shared/GlassCard";

export const PredictionSkeleton: React.FC = () => {
  return (
    <div className="w-full space-y-6 animate-pulse">
      {/* Upper Grid Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Side: Neural Net Status */}
        <GlassCard className="col-span-1 lg:col-span-2 border-white/5 flex flex-col justify-between min-h-[300px]">
          <div className="space-y-4">
            <div className="h-4 bg-space-850 rounded-lg w-1/4" />
            <div className="h-8 bg-space-850 rounded-lg w-3/4" />
            <div className="space-y-2 pt-4">
              <div className="h-3 bg-space-850 rounded-md w-full" />
              <div className="h-3 bg-space-850 rounded-md w-5/6" />
              <div className="h-3 bg-space-850 rounded-md w-4/5" />
            </div>
          </div>
          <div className="h-10 bg-space-850 rounded-xl w-32 mt-6" />
        </GlassCard>

        {/* Right Side: Circular Gauge */}
        <GlassCard className="col-span-1 border-white/5 flex flex-col items-center justify-center min-h-[300px]">
          <div className="h-3 bg-space-850 rounded-md w-1/3 mb-4" />
          <div className="w-32 h-32 rounded-full border-8 border-space-800 flex items-center justify-center">
            <div className="w-16 h-16 rounded-full bg-space-850" />
          </div>
          <div className="h-6 bg-space-850 rounded-full w-24 mt-6" />
        </GlassCard>
      </div>

      {/* Interactive Graph Panel Skeleton */}
      <GlassCard className="border-white/5 w-full min-h-[400px] flex flex-col justify-between p-0 overflow-hidden">
        <div className="border-b border-white/10 px-6 py-4 flex justify-between items-center bg-space-950/20">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-space-850" />
            <div className="space-y-2">
              <div className="h-3 bg-space-850 rounded w-32" />
              <div className="h-2 bg-space-850 rounded w-16" />
            </div>
          </div>
          <div className="h-7 bg-space-850 rounded-lg w-36" />
        </div>
        <div className="p-6 flex flex-col gap-4">
          <div className="w-full h-64 bg-space-900/30 rounded-xl border border-white/5 flex items-center justify-center">
            <span className="text-xs text-slate-500 font-mono">Initializing ExoVision Neural Tensor Pipeline...</span>
          </div>
        </div>
      </GlassCard>

      {/* Transit Parameters Skeletons */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 w-full">
        {Array.from({ length: 4 }).map((_, idx) => (
          <GlassCard key={idx} className="border-white/5 bg-space-950/20 p-5 flex flex-col justify-between min-h-[120px]">
            <div className="flex justify-between items-start">
              <div className="space-y-2 w-3/4">
                <div className="h-3 bg-space-850 rounded w-1/2" />
                <div className="h-6 bg-space-850 rounded w-3/4" />
              </div>
              <div className="w-8 h-8 rounded-lg bg-space-850" />
            </div>
            <div className="h-2 bg-space-850 rounded w-full mt-4" />
          </GlassCard>
        ))}
      </div>
    </div>
  );
};
