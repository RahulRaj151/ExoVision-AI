import React from "react";

export const Footer: React.FC = () => {
  return (
    <footer className="w-full py-8 px-6 mt-auto border-t border-white/5 glass-panel/20 text-center text-xs text-slate-500 font-mono">
      <div className="max-w-6xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
        <div>
          &copy; {new Date().getFullYear()} ExoVision AI. All rights reserved.
        </div>
        <div className="flex items-center gap-6">
          <a href="#docs" className="hover:text-accent-cyan transition-colors">API Open Docs</a>
          <a href="#nasa" className="hover:text-accent-cyan transition-colors">Kepler Archive</a>
          <a href="#tess" className="hover:text-accent-cyan transition-colors">TESS Mission</a>
        </div>
        <div className="text-[10px] text-slate-600">
          Powered by Deep Convolutional Transit Search v1.0.0
        </div>
      </div>
    </footer>
  );
};
