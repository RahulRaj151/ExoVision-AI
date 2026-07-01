import React from "react";
import { motion } from "framer-motion";
import { cn } from "../../services/utils";

interface GlassCardProps {
  children: React.ReactNode;
  className?: string;
  hoverEffect?: boolean;
  onClick?: () => void;
  glowColor?: "cyan" | "purple" | "pink" | "none";
}

export const GlassCard: React.FC<GlassCardProps> = ({
  children,
  className,
  hoverEffect = false,
  onClick,
  glowColor = "none"
}) => {
  const glowStyles = {
    cyan: "hover:shadow-[0_0_30px_rgba(0,240,255,0.25)] hover:border-accent-cyan/30",
    purple: "hover:shadow-[0_0_30px_rgba(155,93,229,0.25)] hover:border-accent-purple/30",
    pink: "hover:shadow-[0_0_30px_rgba(241,91,181,0.25)] hover:border-accent-pink/30",
    none: ""
  };

  const cardClasses = cn(
    "glass-panel rounded-2xl p-6 transition-all duration-300",
    hoverEffect && "cursor-pointer transform hover:-translate-y-1",
    glowColor !== "none" && glowStyles[glowColor],
    className
  );

  if (hoverEffect || onClick) {
    return (
      <motion.div
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        onClick={onClick}
        className={cardClasses}
      >
        {children}
      </motion.div>
    );
  }

  return <div className={cardClasses}>{children}</div>;
};
