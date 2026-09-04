import axios from "axios";

const API = axios.create({
    baseURL: "http://127.0.0.1:8000",
    headers: {
        "Content-Type": "application/json",
    },
});

export const getSummary = async () => {
    const response = await API.get("/summary");
    return response.data;
};

export const getHighRiskTransactions = async (limit = 10) => {
    const response = await API.get(`/high-risk?limit=${limit}`);
    return response.data;
};

export default API;