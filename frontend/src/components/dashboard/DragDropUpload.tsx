import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { UploadCloud, FileText, AlertTriangle, RefreshCw } from "lucide-react";

interface DragDropUploadProps {
  onFileSelect: (file: File) => void;
  isUploading: boolean;
  uploadProgress: number;
  errorMsg: string | null;
}

export const DragDropUpload: React.FC<DragDropUploadProps> = ({
  onFileSelect,
  isUploading,
  uploadProgress,
  errorMsg,
}) => {
  const [isDragActive, setIsDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setIsDragActive(true);
    } else if (e.type === "dragleave") {
      setIsDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      validateAndProcess(file);
    }
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      validateAndProcess(file);
    }
  };

  const validateAndProcess = (file: File) => {
    const ext = file.name.split(".").pop()?.toLowerCase();
    if (ext !== "csv" && ext !== "json" && ext !== "txt") {
      return; // Parent component handles validation/error mapping
    }
    setSelectedFile(file);
    onFileSelect(file);
  };

  const clearSelection = () => {
    setSelectedFile(null);
  };

  return (
    <div className="w-full">
      <input
        type="file"
        id="file-upload-input"
        className="hidden"
        accept=".csv,.txt,.json"
        onChange={handleFileInput}
        disabled={isUploading}
      />

      <label
        htmlFor={!isUploading && !selectedFile ? "file-upload-input" : undefined}
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        className={`relative flex flex-col items-center justify-center w-full min-h-[280px] p-6 border-2 border-dashed rounded-3xl cursor-pointer transition-all duration-300 ${
          isDragActive
            ? "border-accent-cyan bg-accent-cyan/10 shadow-[0_0_20px_rgba(0,240,255,0.15)]"
            : "border-space-600 bg-space-900/30 hover:border-space-500 hover:bg-space-900/50"
        } ${isUploading ? "pointer-events-none" : ""}`}
      >
        <AnimatePresence mode="wait">
          {/* 1. Uploading State */}
          {isUploading && (
            <motion.div
              key="uploading"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="flex flex-col items-center text-center w-full"
            >
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ duration: 1.5, repeat: Infinity, ease: "linear" }}
                className="p-4 bg-accent-cyan/10 rounded-2xl mb-4 border border-accent-cyan/20"
              >
                <RefreshCw className="w-8 h-8 text-accent-cyan" />
              </motion.div>
              <h3 className="font-semibold text-slate-200">Parsing Light Curve Data</h3>
              <p className="text-xs text-slate-400 mt-1 font-mono">
                Running detrending and quality controls...
              </p>
              
              <div className="w-full max-w-[240px] bg-space-950 rounded-full h-1.5 mt-6 border border-white/5 overflow-hidden">
                <motion.div
                  className="bg-gradient-to-r from-accent-cyan to-accent-teal h-1.5 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: `${uploadProgress}%` }}
                  transition={{ duration: 0.3 }}
                />
              </div>
              <span className="text-[10px] text-accent-cyan font-mono mt-2">{uploadProgress}%</span>
            </motion.div>
          )}

          {/* 2. File Selected / Ready State */}
          {!isUploading && selectedFile && (
            <motion.div
              key="selected"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="flex flex-col items-center text-center w-full"
            >
              <div className="p-4 bg-accent-teal/10 rounded-2xl mb-4 border border-accent-teal/20">
                <FileText className="w-8 h-8 text-accent-teal" />
              </div>
              <h3 className="font-semibold text-slate-200 truncate max-w-xs sm:max-w-md">
                {selectedFile.name}
              </h3>
              <p className="text-xs text-slate-400 mt-1 font-mono">
                {(selectedFile.size / 1024).toFixed(1)} KB &bull; Data loaded
              </p>

              {errorMsg && (
                <div className="mt-4 flex items-center gap-2 px-4 py-2 bg-accent-pink/10 border border-accent-pink/20 rounded-xl text-accent-pink text-xs max-w-sm">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{errorMsg}</span>
                </div>
              )}

              <div className="flex gap-3 mt-6">
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    clearSelection();
                  }}
                  className="px-4 py-2 border border-white/10 rounded-xl text-xs font-semibold text-slate-400 hover:text-slate-200 hover:bg-white/5 transition-all"
                >
                  Remove
                </button>
                <label
                  htmlFor="file-upload-input"
                  className="px-4 py-2 bg-gradient-to-r from-accent-cyan to-accent-teal rounded-xl text-xs font-semibold text-space-950 shadow-[0_0_15px_rgba(0,240,255,0.3)] hover:opacity-90 hover:scale-105 active:scale-95 transition-all cursor-pointer"
                >
                  Change File
                </label>
              </div>
            </motion.div>
          )}

          {/* 3. Idle / Drag Area State */}
          {!isUploading && !selectedFile && (
            <motion.div
              key="idle"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="flex flex-col items-center text-center w-full"
            >
              <div className="p-4 bg-space-850/50 rounded-2xl mb-4 border border-white/5 shadow-inner">
                <UploadCloud className="w-8 h-8 text-slate-400" />
              </div>
              <h3 className="font-semibold text-slate-200 text-sm sm:text-base">
                Upload light curve file
              </h3>
              <p className="text-xs text-slate-500 mt-2 max-w-xs leading-relaxed">
                Drag and drop your telemetry file here, or <span className="text-accent-cyan font-medium">browse local files</span>
              </p>
              <div className="flex gap-4 mt-6 text-[10px] text-slate-500 font-mono">
                <span>CSV</span>
                <span>&bull;</span>
                <span>TXT</span>
                <span>&bull;</span>
                <span>JSON</span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </label>
    </div>
  );
};
