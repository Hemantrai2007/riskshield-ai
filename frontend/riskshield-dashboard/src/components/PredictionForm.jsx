import { useState } from "react";
import { Gauge, ShieldAlert } from "lucide-react";

import { predictTransaction } from "../services/api";

const DEFAULT_FORM = {
    amount: "250",
    country: "",
    device: "",
    channel: "",
    hour: "12",
    num_items: "1",
    coupon_applied: false,
};

const PredictionForm = ({ options = {} }) => {

    const [form, setForm] = useState(DEFAULT_FORM);
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const update = (field) => (event) => {
        setForm((current) => ({
            ...current,
            [field]:
                event.target.type === "checkbox"
                    ? event.target.checked
                    : event.target.value,
        }));
    };

    const handleSubmit = async (event) => {

        event.preventDefault();

        setLoading(true);
        setError(null);

        const payload = {
            amount: Number(form.amount) || 0,
            country: form.country || undefined,
            device: form.device || undefined,
            channel: form.channel || undefined,
            hour: Math.min(23, Math.max(0, Number(form.hour) || 0)),
            num_items: Math.max(1, Number(form.num_items) || 1),
            coupon_applied: form.coupon_applied ? 1 : 0,
        };

        try {

            const data = await predictTransaction(payload);
            setResult(data);

        } catch (err) {

            console.error("Prediction error:", err);

            const detail =
                err?.response?.data?.detail ||
                "Prediction failed. Make sure the FastAPI server is running.";

            setError(
                typeof detail === "string"
                    ? detail
                    : JSON.stringify(detail)
            );

            setResult(null);

        } finally {

            setLoading(false);

        }

    };

    const selectField = (field, label, values) => (

        <label className="form-field">

            <span>{label}</span>

            <select value={form[field]} onChange={update(field)}>

                <option value="">Default (Unknown)</option>

                {(values || []).map((value) => (
                    <option key={value} value={value}>
                        {value}
                    </option>
                ))}

            </select>

        </label>

    );

    return (

        <div className="prediction-layout">

            <form
                className="prediction-form"
                onSubmit={handleSubmit}
            >

                <label className="form-field">

                    <span>Amount (₹)</span>

                    <input
                        type="number"
                        min="0"
                        step="0.01"
                        value={form.amount}
                        onChange={update("amount")}
                        required
                    />

                </label>

                {selectField("country", "Country", options.countries)}

                {selectField("device", "Device", options.devices)}

                {selectField("channel", "Channel", options.channels)}

                <label className="form-field">

                    <span>Hour of day (0–23)</span>

                    <input
                        type="number"
                        min="0"
                        max="23"
                        value={form.hour}
                        onChange={update("hour")}
                    />

                </label>

                <label className="form-field">

                    <span>Number of items</span>

                    <input
                        type="number"
                        min="1"
                        value={form.num_items}
                        onChange={update("num_items")}
                    />

                </label>

                <label className="checkbox-field">

                    <input
                        type="checkbox"
                        checked={form.coupon_applied}
                        onChange={update("coupon_applied")}
                    />

                    <span>Coupon applied</span>

                </label>

                <button
                    type="submit"
                    className="primary-btn"
                    disabled={loading}
                >

                    <Gauge size={16} />

                    {loading ? "Scoring..." : "Score transaction"}

                </button>

            </form>


            <div className="prediction-result">

                {error && (
                    <div className="error-box">
                        <ShieldAlert size={18} />
                        <span>{error}</span>
                    </div>
                )}

                {!result && !error && (
                    <div className="empty-state">
                        Enter transaction details and score it live with the ML model.
                    </div>
                )}

                {result && (

                    <>

                        <div className="result-head">

                            <div className="score-circle small">
                                <div>
                                    <strong>{Number(result.risk_score).toFixed(1)}</strong>
                                    <span>/100</span>
                                </div>
                            </div>

                            <div>

                                <span
                                    className={`risk-badge ${String(
                                        result.risk_level
                                    ).toLowerCase()}`}
                                >
                                    {result.risk_level} RISK
                                </span>

                                <p className="result-probability">
                                    Fraud probability:{" "}
                                    <strong>
                                        {(Number(result.fraud_probability) * 100).toFixed(1)}%
                                    </strong>
                                </p>

                                <p className="result-recommendation">
                                    Recommendation:{" "}
                                    <strong>{result.recommendation}</strong>
                                </p>

                            </div>

                        </div>

                        <ul className="reasons-list">

                            {(result.risk_reasons || []).map((reason) => (
                                <li key={reason}>{reason}</li>
                            ))}

                        </ul>

                    </>

                )}

            </div>

        </div>

    );

};

export default PredictionForm;
