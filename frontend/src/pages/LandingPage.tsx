import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { GlassCard } from "../components/shared/GlassCard";
import { Activity, Cpu, Database, ChevronRight, Globe, Compass } from "lucide-react";

export const LandingPage: React.FC = () => {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: { staggerChildren: 0.2, delayChildren: 0.1 },
    },
  };

  const itemVariants = {
    hidden: { y: 30, opacity: 0 },
    visible: { y: 0, opacity: 1, transition: { type: "spring" as const, stiffness: 100 } },
  };

  const exoplanetStats = [
    { label: "Confirmed Planets", count: "5,600+", color: "from-accent-cyan to-accent-teal" },
    { label: "Transit Discoveries", count: "4,100+", color: "from-accent-purple to-accent-pink" },
    { label: "ExoVision Accuracy", count: "98.4%", color: "from-accent-cyan to-accent-purple" },
  ];

  const features = [
    {
      title: "Neural Transit Search",
      desc: "Deep residual convolutional layers optimized for low SNR transit dip pattern matching.",
      icon: Cpu,
      color: "text-accent-cyan bg-accent-cyan/10",
    },
    {
      title: "Median Filter Detrending",
      desc: "Robust rolling-median filters automatically remove stellar rotation and spot variability.",
      icon: Activity,
      color: "text-accent-teal bg-accent-teal/10",
    },
    {
      title: "Interactive Phase Folding",
      desc: "Zoom, pan, and hover over individual folded data points layered with our fitted model.",
      icon: Compass,
      color: "text-accent-purple bg-accent-purple/10",
    },
    {
      title: "Kepler & TESS Ready",
      desc: "Accepts raw telemetry files from Kepler Space Telescope and TESS Missions.",
      icon: Database,
      color: "text-accent-pink bg-accent-pink/10",
    },
  ];

  return (
    <div className="max-w-6xl mx-auto px-6 py-12 md:py-20 relative overflow-hidden">
      {/* Background radial neon glows */}
      <div className="absolute top-20 left-10 w-96 h-96 bg-accent-purple/10 rounded-full blur-[100px] pointer-events-none -z-10" />
      <div className="absolute bottom-20 right-10 w-96 h-96 bg-accent-cyan/10 rounded-full blur-[100px] pointer-events-none -z-10" />

      {/* Hero Section */}
      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        className="text-center max-w-3xl mx-auto space-y-8"
      >
        <motion.div variants={itemVariants} className="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-accent-cyan/20 bg-accent-cyan/5 text-accent-cyan text-xs font-mono tracking-widest uppercase">
          <Globe className="w-3.5 h-3.5 animate-spin" style={{ animationDuration: "10s" }} />
          <span>Next-Gen Exoplanet Identification</span>
        </motion.div>

        <motion.h1
          variants={itemVariants}
          className="text-4xl sm:text-5xl md:text-6xl font-extrabold tracking-tight leading-tight"
        >
          Detect Exoplanets from{" "}
          <span className="bg-clip-text text-transparent bg-gradient-to-r from-accent-cyan via-accent-teal to-accent-purple text-glow-cyan">
            Stellar Light Curves
          </span>
        </motion.h1>

        <motion.p
          variants={itemVariants}
          className="text-slate-400 text-sm sm:text-base md:text-lg max-w-2xl mx-auto leading-relaxed"
        >
          ExoVision AI utilizes deep learning to automatically detect exoplanetary transit events within high-cadence space telescope photometry data.
        </motion.p>

        <motion.div variants={itemVariants} className="flex flex-col sm:flex-row gap-4 justify-center pt-4">
          <Link
            to="/dashboard"
            className="group px-8 py-3.5 bg-gradient-to-r from-accent-cyan to-accent-teal text-space-950 font-bold rounded-2xl shadow-[0_0_20px_rgba(0,240,255,0.4)] hover:shadow-[0_0_35px_rgba(0,240,255,0.6)] hover:scale-105 active:scale-95 transition-all flex items-center justify-center gap-2"
          >
            <span>Analyze Light Curve</span>
            <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
          </Link>
          <a
            href="#science"
            className="px-8 py-3.5 border border-white/10 rounded-2xl font-bold text-slate-300 hover:text-white hover:bg-white/5 transition-all flex items-center justify-center"
          >
            How it works
          </a>
        </motion.div>
      </motion.div>

      {/* Exoplanet Mission Statistics Showcase */}
      <motion.div
        initial={{ opacity: 0, y: 40 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.6, duration: 0.8 }}
        className="grid grid-cols-1 sm:grid-cols-3 gap-6 mt-16 md:mt-24"
      >
        {exoplanetStats.map((stat, index) => (
          <GlassCard
            key={index}
            className="text-center p-6 border-white/5 bg-space-950/20 backdrop-blur-md relative overflow-hidden"
          >
            <div className={`absolute top-0 left-0 w-full h-[2px] bg-gradient-to-r ${stat.color}`} />
            <span className="text-3xl sm:text-4xl font-extrabold font-mono text-white tracking-tight">
              {stat.count}
            </span>
            <span className="block text-xs font-mono uppercase text-slate-500 tracking-widest mt-2">
              {stat.label}
            </span>
          </GlassCard>
        ))}
      </motion.div>

      {/* Feature Grids */}
      <div id="science" className="mt-24 md:mt-32 border-t border-white/5 pt-20">
        <div className="text-center max-w-2xl mx-auto space-y-4 mb-16">
          <h2 className="text-2xl sm:text-3xl font-bold tracking-tight">
            Scientific Signal Processing Suite
          </h2>
          <p className="text-slate-400 text-xs sm:text-sm font-sans">
            Our pipeline combines classical digital signal processing with deep learning models to screen, process, and confirm exoplanet transit signatures.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {features.map((feat, index) => {
            const Icon = feat.icon;
            return (
              <GlassCard
                key={index}
                className="flex items-start gap-4 p-6 border-white/5 hover:border-white/10 transition-all"
                glowColor="cyan"
              >
                <div className={`p-3 rounded-xl ${feat.color}`}>
                  <Icon className="w-6 h-6" />
                </div>
                <div className="space-y-2">
                  <h3 className="font-semibold text-slate-200">{feat.title}</h3>
                  <p className="text-xs text-slate-400 leading-relaxed">{feat.desc}</p>
                </div>
              </GlassCard>
            );
          })}
        </div>
      </div>
    </div>
  );
};
