import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export interface DataSummary {
  observations_count: number;
  duration_days: number;
  mean_flux: number;
  std_dev_flux: number;
  columns_found: string[];
}

export interface PredictionResult {
  label: string;
  confidence: number;
  orbital_period_days: number;
  transit_depth_ppm: number;
  transit_duration_hours: number;
  transit_epoch_bjd: number;
  snr: number;
  transit_fit_params?: {
    ingress_duration_mins?: number;
    impact_parameter_b?: number;
    stellar_radius_solar?: number;
    planet_radius_earth?: number;
  };
}

export interface UploadResponse {
  file_id: string;
  filename: string;
  summary: DataSummary;
}

export interface PlotSeries {
  x: number[];
  y: number[];
}

export interface PlotDataResponse {
  file_id: string;
  raw: PlotSeries;
  detrended: PlotSeries;
  folded: PlotSeries;
  model_fit: PlotSeries;
}

export interface HistoryItem {
  id: string;
  filename: string;
  uploaded_at: string;
  summary: DataSummary;
  prediction?: PredictionResult;
}

export const apiService = {
  // File Upload
  uploadFile: async (
    file: File,
    onProgress: (progress: number) => void
  ): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append("file", file);

    const response = await apiClient.post<UploadResponse>("/upload/", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total) {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          // Scale it so that the file transfer accounts for 0-80% of UI progress bar,
          // leaving 80-100% for backend preprocessing, to make it look smooth.
          onProgress(Math.min(90, Math.round(progress * 0.9)));
        }
      },
    });

    onProgress(100);
    return response.data;
  },

  // Trigger Prediction (ML Inference Simulation)
  predictTransit: async (fileId: string, threshold: number = 0.5): Promise<PredictionResult> => {
    const response = await apiClient.post<PredictionResult>("/predict/", {
      file_id: fileId,
      threshold,
    });
    return response.data;
  },

  // Get Plot Data
  getPlotData: async (fileId: string): Promise<PlotDataResponse> => {
    const response = await apiClient.get<PlotDataResponse>(`/plots/${fileId}`);
    return response.data;
  },

  // Get History List
  getHistory: async (): Promise<HistoryItem[]> => {
    const response = await apiClient.get<HistoryItem[]>("/history/");
    return response.data;
  },

  // Get specific prediction detail
  getHistoryItem: async (fileId: string): Promise<HistoryItem> => {
    const response = await apiClient.get<HistoryItem>(`/history/${fileId}`);
    return response.data;
  },

  // Delete prediction item
  deleteHistoryItem: async (fileId: string): Promise<void> => {
    await apiClient.delete(`/history/${fileId}`);
  },

  // Clear all history
  clearHistory: async (): Promise<void> => {
    await apiClient.delete("/history/");
  },
};
