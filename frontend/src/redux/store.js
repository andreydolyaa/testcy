import { configureStore } from '@reduxjs/toolkit';
import logReducer from './logSlice';

export const store = configureStore({
  reducer: {
    log: logReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: false,
    }),
});

export default store;
