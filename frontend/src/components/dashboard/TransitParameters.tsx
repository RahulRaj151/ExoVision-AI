import React from "react";
import { Clock, Eye, Activity, ShieldAlert, Sun, Globe } from "lucide-react";
import { GlassCard } from "../shared/GlassCard";
import { formatNumber } from "../../services/utils";

interface TransitParametersProps {
  period: number;
  depth: number;
  duration: number;
  snr: number;
  fitParams?: {
    ingress_duration_mins?: number;
    impact_parameter_b?: number;
    stellar_radius_solar?: number;
    planet_radius_earth?: number;
  };
}

export const TransitParameters: React.FC<TransitParametersProps> = ({
  period,
  depth,
  duration,
  snr,
  fitParams,
}) => {
  const cards = [
    {
      title: "Orbital Period",
      value: `${formatNumber(period, 4)} days`,
      icon: Clock,
      desc: "Time taken for the planet to complete one full orbit around its host star.",
      color: "text-accent-cyan",
    },
    {
      title: "Transit Depth",
      value: `${formatNumber(depth, 1)} ppm`,
      icon: Eye,
      desc: "Dip in brightness in parts per million. Indicates ratio of planet size to star size.",
      color: "text-accent-purple",
    },
    {
      title: "Transit Duration",
      value: `${formatNumber(duration, 2)} hours`,
      icon: Activity,
      desc: "Time taken for the planet to transit across the disk of the host star.",
      color: "text-accent-teal",
    },
    {
      title: "Signal to Noise Ratio (SNR)",
      value: `${formatNumber(snr, 1)}`,
      icon: ShieldAlert,
      desc: "Signal strength relative to the background noise of the light curve observation.",
      color: "text-accent-pink",
    },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 w-full">
      {cards.map((card, idx) => {
        const Icon = card.icon;
        return (
          <GlassCard
            key={idx}
            className="border-white/5 bg-space-950/20 backdrop-blur-sm p-5 hover:border-white/10 transition-all flex flex-col justify-between"
          >
            <div className="flex items-start justify-between">
              <div>
                <span className="text-slate-400 text-xs font-mono tracking-wider block uppercase">
                  {card.title}
                </span>
                <span className="text-2xl font-extrabold text-white font-mono mt-2 block tracking-tight">
                  {card.value}
                </span>
              </div>
              <div className={`p-2 rounded-xl bg-white/5 ${card.color}`}>
                <Icon className="w-5 h-5" />
              </div>
            </div>
            <p className="text-[11px] text-slate-500 mt-4 leading-normal font-sans">
              {card.desc}
            </p>
          </GlassCard>
        );
      })}

      {/* Astro Fit Parameters Section */}
      {fitParams && (
        <div className="col-span-1 md:col-span-2 lg:col-span-4 mt-6">
          <h4 className="text-xs uppercase tracking-widest text-slate-400 font-mono mb-4">
            Stellar & Planet Physical Estimates
          </h4>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="flex items-center gap-3 p-4 bg-space-900/40 rounded-xl border border-white/5">
              <Sun className="w-5 h-5 text-accent-cyan" />
              <div>
                <span className="text-[10px] text-slate-500 uppercase tracking-wider block font-mono">
                  Host Star Radius
                </span>
                <span className="text-sm font-semibold text-slate-200 font-mono">
                  {formatNumber(fitParams.stellar_radius_solar || 1.0, 2)} R☉
                </span>
              </div>
            </div>
            
            <div className="flex items-center gap-3 p-4 bg-space-900/40 rounded-xl border border-white/5">
              <Globe className="w-5 h-5 text-accent-purple" />
              <div>
                <span className="text-[10px] text-slate-500 uppercase tracking-wider block font-mono">
                  Planet Size Estimate
                </span>
                <span className="text-sm font-semibold text-slate-200 font-mono">
                  {formatNumber(fitParams.planet_radius_earth || 1.0, 2)} R⊕
                </span>
              </div>
            </div>

            <div className="flex items-center gap-3 p-4 bg-space-900/40 rounded-xl border border-white/5">
              <Clock className="w-5 h-5 text-accent-teal" />
              <div>
                <span className="text-[10px] text-slate-500 uppercase tracking-wider block font-mono">
                  Ingress/Egress Time
                </span>
                <span className="text-sm font-semibold text-slate-200 font-mono">
                  {formatNumber(fitParams.ingress_duration_mins || 15.0, 1)} minutes
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
