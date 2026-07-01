import React from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import { StarryBackground } from "./components/shared/StarryBackground";
import { Navbar } from "./components/shared/Navbar";
import { Footer } from "./components/shared/Footer";
import { LandingPage } from "./pages/LandingPage";
import { UploadDashboard } from "./pages/UploadDashboard";
import { PredictionResults } from "./pages/PredictionResults";
import { HistoryPage } from "./pages/HistoryPage";
import { SettingsPage } from "./pages/SettingsPage";

export const App: React.FC = () => {
  return (
    <Router>
      <div className="flex flex-col min-h-screen relative overflow-hidden bg-space-gradient bg-fixed">
        {/* Animated Canvas Starfield Background */}
        <StarryBackground />
        
        {/* Neon nebula glows */}
        <div className="absolute inset-0 bg-nebula-gradient pointer-events-none -z-10" />

        {/* Global Navigation Header */}
        <Navbar />

        {/* Main Routed Content */}
        <main className="flex-1 w-full relative z-10">
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/dashboard" element={<UploadDashboard />} />
            <Route path="/dashboard/results/:fileId" element={<PredictionResults />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            
            {/* Fallback routing */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>

        {/* Global Footnotes */}
        <Footer />
      </div>
    </Router>
  );
};

export default App;
