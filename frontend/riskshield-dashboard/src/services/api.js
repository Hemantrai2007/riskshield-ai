import axios from "axios";

export const API_BASE_URL =
    import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const API = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        "Content-Type": "application/json",
    },
});

export const getHealth = async () =>
    (await API.get("/health")).data;

export const getSummary = async () =>
    (await API.get("/summary")).data;

export const getAnalytics = async () =>
    (await API.get("/analytics")).data;

export const getMeta = async () =>
    (await API.get("/meta")).data;

export const getTransactions = async (params = {}) =>
    (await API.get("/transactions", { params })).data;

export const getHighRiskTransactions = async (limit = 10) =>
    (await API.get("/high-risk", { params: { limit } })).data;

export const predictTransaction = async (payload) =>
    (await API.post("/predict", payload)).data;

export default API;
