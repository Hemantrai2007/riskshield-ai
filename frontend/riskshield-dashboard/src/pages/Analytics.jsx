import { useEffect } from "react";

import {
    Activity,
    BarChart3,
    BrainCircuit,
    Globe2,
    ShieldAlert,
    Smartphone,
    Wallet,
} from "lucide-react";

import PageHeader from "../components/PageHeader";
import BreakdownChart from "../components/BreakdownChart";
import PredictionForm from "../components/PredictionForm";

import {
    getAnalytics,
    getMeta,
} from "../services/api";

import usePolling from "../hooks/usePolling";

const fetchAnalytics = async () => {

    const [analytics, meta] = await Promise.all([
        getAnalytics(),
        getMeta(),
    ]);

    return { analytics, meta };

};

const Analytics = ({ onConnectionChange = () => {} }) => {

    const {
        data,
        loading,
        error,
        updatedAt,
        refresh,
    } = usePolling(fetchAnalytics, 60000);

    useEffect(() => {
        onConnectionChange(!error);
    }, [error, onConnectionChange]);

    const analytics = data?.analytics || {};
    const meta = data?.meta || {};

    const histogram = (analytics.risk_histogram || []).map((bucket) => ({
        name: bucket.range,
        transactions: bucket.transactions,
    }));

    return (

        <>

            <PageHeader
                icon={<BrainCircuit size={22} />}
                title="AI Analytics"
                subtitle="Portfolio breakdowns and live transaction scoring"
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


            <section className="panel transactions-panel">

                <div className="panel-header">

                    <div>
                        <h3>Score a Transaction</h3>
                        <p>Send details to the ML model and inspect the risk decision</p>
                    </div>

                    <div className="ai-badge">LIVE</div>

                </div>

                <PredictionForm options={meta} />

            </section>


            <section className="dashboard-grid">

                <div className="panel">

                    <div className="panel-header">

                        <div>
                            <h3>Risk Score Distribution</h3>
                            <p>Number of transactions per risk-score band</p>
                        </div>

                        <div className="panel-icon">
                            <BarChart3 size={19} />
                        </div>

                    </div>

                    {loading && !data ? (
                        <div className="loading">Loading analytics...</div>
                    ) : (
                        <BreakdownChart
                            data={histogram}
                            primaryLabel="Transactions"
                            secondaryKey={null}
                        />
                    )}

                </div>


                <div className="panel">

                    <div className="panel-header">

                        <div>
                            <h3>By Channel</h3>
                            <p>Volume and high-risk counts</p>
                        </div>

                        <div className="panel-icon">
                            <Wallet size={19} />
                        </div>

                    </div>

                    <BreakdownChart data={analytics.by_channel || []} />

                </div>

            </section>


            <section className="dashboard-grid">

                <div className="panel">

                    <div className="panel-header">

                        <div>
                            <h3>By Device</h3>
                            <p>Volume and high-risk counts</p>
                        </div>

                        <div className="panel-icon">
                            <Smartphone size={19} />
                        </div>

                    </div>

                    <BreakdownChart data={analytics.by_device || []} />

                </div>


                <div className="panel">

                    <div className="panel-header">

                        <div>
                            <h3>By Country</h3>
                            <p>Volume and high-risk counts</p>
                        </div>

                        <div className="panel-icon">
                            <Globe2 size={19} />
                        </div>

                    </div>

                    <BreakdownChart data={analytics.by_country || []} />

                </div>

            </section>


            <section className="panel transactions-panel">

                <div className="panel-header">

                    <div>
                        <h3>Channel Risk Table</h3>
                        <p>Average risk score and confirmed fraud rate per channel</p>
                    </div>

                    <div className="panel-icon">
                        <Activity size={19} />
                    </div>

                </div>

                <div className="table-wrapper">

                    <table>

                        <thead>

                            <tr>
                                <th>Channel</th>
                                <th>Transactions</th>
                                <th>High Risk</th>
                                <th>Average Risk Score</th>
                                <th>Fraud Rate</th>
                            </tr>

                        </thead>

                        <tbody>

                            {(analytics.by_channel || []).map((row) => (
                                <tr key={row.name}>
                                    <td><strong>{row.name}</strong></td>
                                    <td>{Number(row.transactions).toLocaleString("en-IN")}</td>
                                    <td>{Number(row.high_risk).toLocaleString("en-IN")}</td>
                                    <td>{Number(row.average_risk_score).toFixed(2)}</td>
                                    <td>{Number(row.fraud_rate).toFixed(2)}%</td>
                                </tr>
                            ))}

                        </tbody>

                    </table>

                </div>

            </section>

        </>

    );

};

export default Analytics;
