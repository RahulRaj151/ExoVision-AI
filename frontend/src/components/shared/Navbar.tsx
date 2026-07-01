import React from "react";
import { Link, useLocation } from "react-router-dom";
import { Compass, Database, Settings, Activity } from "lucide-react";
import { motion } from "framer-motion";

export const Navbar: React.FC = () => {
  const location = useLocation();
  const path = location.pathname;

  const links = [
    { name: "Landing", path: "/", icon: Compass },
    { name: "Dashboard", path: "/dashboard", icon: Activity },
    { name: "History", path: "/history", icon: Database },
    { name: "Settings", path: "/settings", icon: Settings },
  ];

  return (
    <header className="sticky top-0 z-50 w-full glass-panel border-b border-white/10 px-6 py-4 flex items-center justify-between">
      <Link to="/" className="flex items-center gap-3 group">
        <div className="relative w-10 h-10 rounded-xl bg-gradient-to-tr from-accent-cyan to-accent-purple flex items-center justify-center shadow-[0_0_15px_rgba(0,240,255,0.4)] group-hover:scale-105 transition-transform">
          <Activity className="w-5 h-5 text-white animate-pulse" />
          <div className="absolute inset-0 rounded-xl bg-white/20 opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>
        <div>
          <span className="font-extrabold text-lg tracking-wider bg-clip-text text-transparent bg-gradient-to-r from-white via-slate-200 to-accent-cyan">
            EXOVISION AI
          </span>
          <span className="block text-[10px] text-accent-cyan tracking-widest font-mono uppercase">
            Deep Space Transit Engine
          </span>
        </div>
      </Link>

      <nav className="flex items-center gap-2">
        {links.map((link) => {
          const Icon = link.icon;
          const isActive = path === link.path || (link.path !== "/" && path.startsWith(link.path));
          
          return (
            <Link
              key={link.path}
              to={link.path}
              className={`relative px-4 py-2 rounded-xl flex items-center gap-2 text-sm font-medium transition-all duration-300 ${
                isActive
                  ? "text-accent-cyan bg-white/5"
                  : "text-slate-400 hover:text-slate-100 hover:bg-white/5"
              }`}
            >
              <Icon className={`w-4 h-4 ${isActive ? "text-accent-cyan" : "text-slate-400"}`} />
              <span className="hidden md:inline">{link.name}</span>
              
              {isActive && (
                <motion.div
                  layoutId="activeNavIndicator"
                  className="absolute bottom-0 left-4 right-4 h-[2px] bg-gradient-to-r from-accent-cyan to-accent-teal rounded-full"
                  transition={{ type: "spring", stiffness: 380, damping: 30 }}
                />
              )}
            </Link>
          );
        })}
      </nav>
    </header>
  );
};
