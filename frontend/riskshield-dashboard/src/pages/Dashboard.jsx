import { useEffect } from "react";

import {
    Activity,
    ArrowUpRight,
    CheckCircle,
    AlertTriangle,
    ShieldAlert,
    TrendingUp,
} from "lucide-react";

import PageHeader from "../components/PageHeader";
import StatCard from "../components/StatCard";
import RiskChart from "../components/RiskChart";
import TrendChart from "../components/TrendChart";
import TransactionTable from "../components/TransactionTable";

import {
    getSummary,
    getHighRiskTransactions,
} from "../services/api";

import usePolling from "../hooks/usePolling";


const fetchDashboard = async () => {

    const [summary, highRisk] = await Promise.all([
        getSummary(),
        getHighRiskTransactions(10),
    ]);

    return {
        summary,
        transactions: Array.isArray(highRisk)
            ? highRisk
            : highRisk.transactions || [],
    };

};


const Dashboard = ({ onConnectionChange = () => {} }) => {

    const {
        data,
        loading,
        error,
        updatedAt,
        refresh,
    } = usePolling(fetchDashboard);

    useEffect(() => {
        onConnectionChange(!error);
    }, [error, onConnectionChange]);

    const summary = data?.summary;
    const transactions = data?.transactions || [];

    const distribution = summary?.risk_distribution || {};
    const recommendations = summary?.recommendations || {};

    const total = Number(summary?.total_transactions || 0);
    const low = Number(distribution.LOW || 0);
    const medium = Number(distribution.MEDIUM || 0);
    const high = Number(distribution.HIGH || 0);
    const average = Number(summary?.average_risk_score || 0);
    const fraudRate = Number(summary?.fraud_rate || 0);

    const approved = Number(recommendations.APPROVE || low);

    const approvalRate =
        total > 0
            ? ((approved / total) * 100).toFixed(1)
            : "0.0";

    return (

        <>

            <PageHeader
                icon={<Activity size={22} />}
                title="Risk Dashboard"
                subtitle="Monitor transaction risk and AI-generated financial insights"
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


            <section className="stats-grid">

                <StatCard
                    title="Total Transactions"
                    value={total.toLocaleString("en-IN")}
                    description={
                        summary
                            ? `${fraudRate}% confirmed fraud rate`
                            : "Transactions analyzed"
                    }
                    icon={<ArrowUpRight />}
                    type="blue"
                />

                <StatCard
                    title="Approved"
                    value={approved.toLocaleString("en-IN")}
                    description={`${approvalRate}% approval rate`}
                    icon={<CheckCircle />}
                    type="green"
                />

                <StatCard
                    title="Under Monitoring"
                    value={Number(recommendations.MONITOR || medium).toLocaleString("en-IN")}
                    description="Medium-risk transactions"
                    icon={<AlertTriangle />}
                    type="yellow"
                />

                <StatCard
                    title="High Risk"
                    value={high.toLocaleString("en-IN")}
                    description="Manual review required"
                    icon={<ShieldAlert />}
                    type="red"
                />

            </section>


            <section className="dashboard-grid">

                <div className="panel">

                    <div className="panel-header">

                        <div>
                            <h3>Risk Distribution</h3>
                            <p>Transaction classification across the portfolio</p>
                        </div>

                        <div className="panel-icon">
                            <TrendingUp size={19} />
                        </div>

                    </div>

                    {loading ? (
                        <div className="loading">Loading analytics...</div>
                    ) : (
                        <RiskChart data={distribution} />
                    )}

                </div>


                <div className="panel">

                    <div className="panel-header">

                        <div>
                            <h3>AI Risk Overview</h3>
                            <p>Model-generated analysis</p>
                        </div>

                        <div className="ai-badge">AI</div>

                    </div>

                    <div className="risk-score-area">

                        <div className="score-circle">
                            <div>
                                <strong>{average.toFixed(2)}</strong>
                                <span>/100</span>
                            </div>
                        </div>

                        <div className="score-info">
                            <h4>Average Risk Score</h4>
                            <p>Overall transaction portfolio risk</p>
                        </div>

                    </div>

                    <div className="insight-box">

                        <div className="insight-icon">💡</div>

                        <div>
                            <strong>AI Insight</strong>
                            <p>
                                The system detected <strong>{high}</strong> high-risk
                                transactions requiring manual review.
                            </p>
                        </div>

                    </div>

                </div>

            </section>


            <section className="panel transactions-panel">

                <div className="panel-header">

                    <div>
                        <h3>Risk Trend</h3>
                        <p>Daily transaction volume and high-risk flags</p>
                    </div>

                    <div className="transaction-count neutral">
                        {(summary?.trend || []).length} <span>days</span>
                    </div>

                </div>

                {loading ? (
                    <div className="loading">Loading trend...</div>
                ) : (
                    <TrendChart data={summary?.trend || []} />
                )}

            </section>


            <section className="panel transactions-panel">

                <div className="panel-header">

                    <div>
                        <h3>High-Risk Transactions</h3>
                        <p>Review transactions flagged by the AI engine</p>
                    </div>

                    <div className="transaction-count">
                        {transactions.length}
                        <span>flagged</span>
                    </div>

                </div>

                {loading ? (
                    <div className="loading">Loading transactions...</div>
                ) : (
                    <TransactionTable transactions={transactions} />
                )}

            </section>


            <footer>
                <div>
                    <strong>RiskShield AI</strong>
                    <span>Intelligent Financial Risk Controller</span>
                </div>
                <span>ML • FastAPI • React</span>
            </footer>

        </>

    );

};

export default Dashboard;
