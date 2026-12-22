import { useEffect } from "react";

import {
    CheckCircle,
    Server,
    Settings as SettingsIcon,
    ShieldAlert,
    XCircle,
} from "lucide-react";

import PageHeader from "../components/PageHeader";

import {
    API_BASE_URL,
    getHealth,
    getMeta,
} from "../services/api";

import usePolling from "../hooks/usePolling";

const fetchSettings = async () => {

    const [health, meta] = await Promise.all([
        getHealth(),
        getMeta(),
    ]);

    return { health, meta };

};

const Settings = ({ onConnectionChange = () => {} }) => {

    const {
        data,
        loading,
        error,
        updatedAt,
        refresh,
    } = usePolling(fetchSettings, 60000);

    useEffect(() => {
        onConnectionChange(!error);
    }, [error, onConnectionChange]);

    const health = data?.health || {};
    const meta = data?.meta || {};

    const rows = [
        ["API base URL", API_BASE_URL],
        ["Service", health.service || "—"],
        ["Health status", health.status || "—"],
        ["Model loaded", health.model_loaded ? "Yes" : "No"],
        ["Data loaded", health.data_loaded ? "Yes" : "No"],
        [
            "Data last updated",
            meta.updated_at
                ? new Date(meta.updated_at).toLocaleString("en-IN")
                : "—",
        ],
    ];

    if (!loading) {
        rows.push([
            "Ranked transactions",
            Number(meta.total_transactions || 0).toLocaleString("en-IN"),
        ]);
    }

    return (

        <>

            <PageHeader
                icon={<SettingsIcon size={22} />}
                title="Settings"
                subtitle="Connection and model status for the RiskShield API"
                loading={loading}
                updatedAt={updatedAt}
                onRefresh={refresh}
            />


            {error && (
                <div className="error-box">
                    <ShieldAlert size={20} />
                    <span>{error}</span>
                </div>
            )}


            <section className="dashboard-grid">

                <div className="panel">

                    <div className="panel-header">

                        <div>
                            <h3>API Connection</h3>
                            <p>Read from FastAPI /health and /meta</p>
                        </div>

                        <div className="panel-icon">
                            <Server size={19} />
                        </div>

                    </div>

                    <div className="settings-list">

                        {rows.map(([label, value]) => (
                            <div className="settings-row" key={label}>
                                <span>{label}</span>
                                <strong>{String(value)}</strong>
                            </div>
                        ))}

                    </div>

                    <div className="insight-box">

                        <div className="insight-icon">
                            {error ? <XCircle size={17} /> : <CheckCircle size={17} />}
                        </div>

                        <div>
                            <strong>Override the API URL</strong>
                            <p>
                                Set <code>VITE_API_URL</code> in a{" "}
                                <code>.env</code> file to point the dashboard at a
                                different backend host.
                            </p>
                        </div>

                    </div>

                </div>


                <div className="panel">

                    <div className="panel-header">

                        <div>
                            <h3>Filter Options</h3>
                            <p>Values served by /meta</p>
                        </div>

                        <div className="panel-icon">
                            <SettingsIcon size={19} />
                        </div>

                    </div>

                    <div className="settings-list">

                        {[
                            ["Risk levels", meta.risk_levels],
                            ["Recommendations", meta.recommendations],
                            ["Channels", meta.channels],
                            ["Devices", meta.devices],
                            ["Countries", meta.countries],
                        ].map(([label, values]) => (
                            <div className="settings-row" key={label}>
                                <span>{label}</span>
                                <strong>{(values || []).join(", ") || "—"}</strong>
                            </div>
                        ))}

                    </div>

                </div>

            </section>

        </>

    );

};

export default Settings;
