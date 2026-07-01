import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiService, type HistoryItem } from "../services/api";
import { GlassCard } from "../components/shared/GlassCard";
import { Search, Database, Trash2, FileText, Calendar, ChevronRight } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { formatNumber } from "../services/utils";

export const HistoryPage: React.FC = () => {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [filterType, setFilterType] = useState<"ALL" | "CONFIRMED_PLANET" | "CANDIDATE" | "FALSE_POSITIVE">("ALL");

  const fetchHistory = async () => {
    setIsLoading(true);
    try {
      const items = await apiService.getHistory();
      setHistory(items);
    } catch (error) {
      console.error("Failed to load history:", error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleDeleteItem = async (e: React.MouseEvent, id: string) => {
    e.preventDefault();
    e.stopPropagation();
    if (!window.confirm("Are you sure you want to delete this telemetry scan?")) return;

    try {
      await apiService.deleteHistoryItem(id);
      setHistory((prev) => prev.filter((item) => item.id !== id));
    } catch (error) {
      console.error("Failed to delete item:", error);
    }
  };

  const handleClearAll = async () => {
    if (!window.confirm("CRITICAL WARNING: This will permanently wipe all telemetry history records and files. Continue?")) return;
    try {
      await apiService.clearHistory();
      setHistory([]);
    } catch (error) {
      console.error("Failed to clear history:", error);
    }
  };

  const getLabelBadge = (label?: string) => {
    if (!label) {
      return (
        <span className="px-2 py-0.5 rounded-full text-[10px] font-mono border border-slate-500/20 bg-slate-500/5 text-slate-400">
          Unalyzed Draft
        </span>
      );
    }

    switch (label) {
      case "CONFIRMED_PLANET":
        return (
          <span className="px-2 py-0.5 rounded-full text-[10px] font-mono border border-accent-cyan/20 bg-accent-cyan/10 text-accent-cyan font-semibold">
            Confirmed Planet
          </span>
        );
      case "CANDIDATE":
        return (
          <span className="px-2 py-0.5 rounded-full text-[10px] font-mono border border-accent-purple/20 bg-accent-purple/10 text-accent-purple font-semibold">
            Candidate Signal
          </span>
        );
      case "FALSE_POSITIVE":
      default:
        return (
          <span className="px-2 py-0.5 rounded-full text-[10px] font-mono border border-accent-pink/20 bg-accent-pink/10 text-accent-pink font-semibold">
            False Positive
          </span>
        );
    }
  };

  // Filters logic
  const filteredHistory = history.filter((item) => {
    const matchesSearch = item.filename.toLowerCase().includes(searchQuery.toLowerCase());
    if (filterType === "ALL") return matchesSearch;
    return matchesSearch && item.prediction?.label === filterType;
  });

  return (
    <div className="max-w-5xl mx-auto px-6 py-12 space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight">Detection Logs</h1>
          <p className="text-slate-400 text-xs mt-1">
            Access past observations, model outputs, and diagnostic fits.
          </p>
        </div>

        {history.length > 0 && (
          <button
            onClick={handleClearAll}
            className="px-4 py-2 border border-accent-pink/20 bg-accent-pink/5 hover:bg-accent-pink/10 text-accent-pink font-semibold rounded-xl text-xs flex items-center gap-1.5 transition-colors self-stretch sm:self-auto justify-center"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Wipe Logs</span>
          </button>
        )}
      </div>

      {/* Controls: Search and Filters */}
      <div className="flex flex-col md:flex-row items-stretch md:items-center justify-between gap-4">
        {/* Search */}
        <div className="relative flex-1">
          <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
          <input
            type="text"
            placeholder="Search by filename..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 bg-space-950/40 rounded-xl border border-white/10 text-sm focus:outline-none focus:border-accent-cyan font-sans transition-all text-slate-200 placeholder-slate-500"
          />
        </div>

        {/* Filters */}
        <div className="flex bg-space-950 rounded-xl border border-white/5 p-1 self-stretch md:self-auto justify-between overflow-x-auto whitespace-nowrap">
          {([
            { id: "ALL", label: "All Runs" },
            { id: "CONFIRMED_PLANET", label: "Confirmed" },
            { id: "CANDIDATE", label: "Candidates" },
            { id: "FALSE_POSITIVE", label: "False Positives" },
          ] as const).map((filter) => (
            <button
              key={filter.id}
              onClick={() => setFilterType(filter.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold tracking-wider transition-all duration-200 ${
                filterType === filter.id
                  ? "bg-white/10 text-accent-cyan"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              {filter.label}
            </button>
          ))}
        </div>
      </div>

      {/* List */}
      <div className="relative">
        {isLoading ? (
          <div className="space-y-4">
            {Array.from({ length: 3 }).map((_, idx) => (
              <div key={idx} className="h-24 bg-space-900/40 border border-white/5 rounded-2xl animate-pulse" />
            ))}
          </div>
        ) : filteredHistory.length === 0 ? (
          <GlassCard className="border-white/5 flex flex-col items-center justify-center text-center py-20 bg-space-950/20 backdrop-blur-sm">
            <div className="p-4 bg-space-900 rounded-2xl mb-4 border border-white/5">
              <Database className="w-8 h-8 text-slate-500" />
            </div>
            <h3 className="font-semibold text-slate-300">No logs matching query</h3>
            <p className="text-xs text-slate-500 mt-1 max-w-xs leading-relaxed">
              {history.length === 0
                ? "No exoplanet searches run yet. Go to Dashboard and upload a light curve."
                : "Try adjusting your search query or class filter tags."}
            </p>
            {history.length === 0 && (
              <Link
                to="/dashboard"
                className="mt-6 px-5 py-2.5 bg-gradient-to-r from-accent-cyan to-accent-teal text-space-950 font-bold rounded-xl text-xs shadow-md"
              >
                Scan Light Curve
              </Link>
            )}
          </GlassCard>
        ) : (
          <div className="space-y-4">
            <AnimatePresence mode="popLayout">
              {filteredHistory.map((item) => (
                <motion.div
                  key={item.id}
                  initial={{ opacity: 0, y: 15 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ type: "spring", stiffness: 100 }}
                >
                  <Link to={item.prediction ? `/dashboard/results/${item.id}` : `/dashboard`}>
                    <GlassCard className="border-white/5 bg-space-900/35 hover:bg-space-850/40 transition-all p-5 hover:border-white/10 hover:shadow-lg hover:shadow-black/10 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 group">
                      {/* Name / Date */}
                      <div className="flex items-center gap-4 w-full sm:w-auto">
                        <div className="p-3 bg-white/5 rounded-xl text-slate-400 group-hover:text-accent-cyan transition-colors shrink-0">
                          <FileText className="w-5 h-5" />
                        </div>
                        <div className="min-w-0">
                          <h3 className="font-semibold text-slate-200 text-sm truncate max-w-[200px] sm:max-w-xs group-hover:text-white transition-colors">
                            {item.filename}
                          </h3>
                          <div className="flex items-center gap-2 mt-1 text-[10px] text-slate-500 font-mono">
                            <Calendar className="w-3.5 h-3.5" />
                            <span>{new Date(item.uploaded_at).toLocaleString()}</span>
                          </div>
                        </div>
                      </div>

                      {/* Stats / Badges / Actions */}
                      <div className="flex items-center justify-between sm:justify-end gap-6 w-full sm:w-auto border-t sm:border-t-0 border-white/5 pt-4 sm:pt-0 shrink-0">
                        {/* Stats mini summary */}
                        <div className="hidden md:flex items-center gap-6 text-[10px] text-slate-500 font-mono">
                          <div>
                            <span className="block text-slate-600">Period</span>
                            <span className="font-bold text-slate-400">
                              {item.prediction ? `${formatNumber(item.prediction.orbital_period_days, 2)}d` : "N/A"}
                            </span>
                          </div>
                          <div>
                            <span className="block text-slate-600">Points</span>
                            <span className="font-bold text-slate-400">
                              {item.summary.observations_count.toLocaleString()}
                            </span>
                          </div>
                        </div>

                        {/* Badge status */}
                        <div className="shrink-0">{getLabelBadge(item.prediction?.label)}</div>

                        {/* Navigation chevron & delete */}
                        <div className="flex items-center gap-3 shrink-0">
                          <button
                            onClick={(e) => handleDeleteItem(e, item.id)}
                            className="p-2 hover:bg-accent-pink/10 text-slate-500 hover:text-accent-pink rounded-lg transition-all"
                            title="Delete record"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                          
                          <ChevronRight className="w-4 h-4 text-slate-500 group-hover:translate-x-1 transition-transform group-hover:text-accent-cyan" />
                        </div>
                      </div>
                    </GlassCard>
                  </Link>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        )}
      </div>
    </div>
  );
};
