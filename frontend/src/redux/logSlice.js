import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';

const API_BASE = '/api';

// Async thunk for uploading log
export const uploadLog = createAsyncThunk(
  'log/upload',
  async (file, { rejectWithValue }) => {
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await axios.post(`${API_BASE}/logs/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data || { message: 'Upload failed' });
    }
  }
);

// Async thunk for fetching analysis results
export const fetchAnalysis = createAsyncThunk(
  'log/fetchAnalysis',
  async (logId, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_BASE}/logs/${logId}/analysis`);
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data || { message: 'Fetch failed' });
    }
  }
);

// Async thunk for downloading processed log
export const downloadProcessedLog = createAsyncThunk(
  'log/download',
  async (logId, { rejectWithValue }) => {
    try {
      const response = await axios.get(`${API_BASE}/logs/${logId}/download`, {
        responseType: 'blob',
      });

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `processed_log_${logId}.json`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      return { success: true };
    } catch (error) {
      return rejectWithValue(error.response?.data || { message: 'Download failed' });
    }
  }
);

const initialState = {
  currentLog: null,
  uploadedFile: null,
  analysis: null,
  loading: false,
  error: null,
  uploadProgress: 0,
};

const logSlice = createSlice({
  name: 'log',
  initialState,
  reducers: {
    setUploadedFile: (state, action) => {
      state.uploadedFile = action.payload;
      state.error = null;
    },
    clearError: (state) => {
      state.error = null;
    },
    resetLog: (state) => {
      state.currentLog = null;
      state.uploadedFile = null;
      state.analysis = null;
      state.error = null;
      state.uploadProgress = 0;
    },
  },
  extraReducers: (builder) => {
    builder
      // Upload log
      .addCase(uploadLog.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(uploadLog.fulfilled, (state, action) => {
        state.loading = false;
        state.currentLog = action.payload.log_id;
        state.analysis = action.payload;
      })
      .addCase(uploadLog.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload?.message || 'Upload failed';
      })

      // Fetch analysis
      .addCase(fetchAnalysis.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchAnalysis.fulfilled, (state, action) => {
        state.loading = false;
        state.analysis = action.payload;
      })
      .addCase(fetchAnalysis.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload?.message || 'Failed to fetch analysis';
      })

      // Download processed log
      .addCase(downloadProcessedLog.pending, (state) => {
        state.loading = true;
      })
      .addCase(downloadProcessedLog.fulfilled, (state) => {
        state.loading = false;
      })
      .addCase(downloadProcessedLog.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload?.message || 'Download failed';
      });
  },
});

export const { setUploadedFile, clearError, resetLog } = logSlice.actions;
export default logSlice.reducer;
