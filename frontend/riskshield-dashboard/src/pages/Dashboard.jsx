import { useEffect, useState } from "react";

import {
    Activity,
    ArrowUpRight,
    CheckCircle,
    AlertTriangle,
    ShieldAlert,
    RefreshCw,
    TrendingUp,
} from "lucide-react";

import Sidebar from "../components/Sidebar";
import StatCard from "../components/StatCard";
import RiskChart from "../components/RiskChart";
import TransactionTable from "../components/TransactionTable";

import {
    getSummary,
    getHighRiskTransactions,
} from "../services/api";


const Dashboard = () => {

    const [summary, setSummary] =
        useState(null);

    const [transactions, setTransactions] =
        useState([]);

    const [loading, setLoading] =
        useState(true);

    const [error, setError] =
        useState(null);


    const loadDashboard = async () => {

        try {

            setLoading(true);
            setError(null);


            const summaryData =
                await getSummary();


            const riskData =
                await getHighRiskTransactions(10);


            setSummary(summaryData);


            if (Array.isArray(riskData)) {

                setTransactions(riskData);

            } else {

                setTransactions(
                    riskData.transactions || []
                );

            }


        } catch (err) {

            console.error(
                "Dashboard error:",
                err
            );

            setError(
                "Unable to connect to the RiskShield API. Make sure FastAPI is running on port 8000."
            );

        } finally {

            setLoading(false);

        }

    };


    useEffect(() => {

        loadDashboard();

    }, []);


    const distribution =
        summary?.risk_distribution || {};


    const recommendations =
        summary?.recommendations || {};


    const total =
        Number(
            summary?.total_transactions || 0
        );


    const low =
        Number(
            distribution.LOW || 0
        );


    const medium =
        Number(
            distribution.MEDIUM || 0
        );


    const high =
        Number(
            distribution.HIGH || 0
        );


    const average =
        Number(
            summary?.average_risk_score || 0
        );


    const approvalRate =
        total > 0
            ? (
                (
                    recommendations.APPROVE ||
                    low
                ) /
                total *
                100
            ).toFixed(1)
            : "0.0";


    return (

        <div className="app">

            <Sidebar />


            <main className="main">

                {/* TOP HEADER */}

                <header className="topbar">

                    <div>

                        <div className="title-row">

                            <div className="title-icon">

                                <Activity
                                    size={22}
                                />

                            </div>

                            <div>

                                <h1>
                                    Risk Dashboard
                                </h1>

                                <p>
                                    Monitor transaction
                                    risk and AI-generated
                                    financial insights
                                </p>

                            </div>

                        </div>

                    </div>


                    <div className="header-right">

                        <div className="system-status">

                            <span className="status-dot"></span>

                            System Online

                        </div>

                        <button
                            className="refresh-btn"
                            onClick={
                                loadDashboard
                            }
                            disabled={loading}
                        >

                            <RefreshCw
                                size={16}
                                className={
                                    loading
                                        ? "spin"
                                        : ""
                                }
                            />

                            Refresh

                        </button>

                    </div>

                </header>


                {/* ERROR */}

                {error && (

                    <div className="error-box">

                        <ShieldAlert size={20} />

                        <span>
                            {error}
                        </span>

                    </div>

                )}


                {/* KPI CARDS */}

                <section className="stats-grid">

                    <StatCard
                        title="Total Transactions"
                        value={total.toLocaleString("en-IN")}
                        description="Transactions analyzed"
                        icon={
                            <ArrowUpRight />
                        }
                        type="blue"
                    />


                    <StatCard
                        title="Approved"
                        value={
                            Number(
                                recommendations.APPROVE ||
                                low
                            ).toLocaleString("en-IN")
                        }
                        description={`${approvalRate}% approval rate`}
                        icon={
                            <CheckCircle />
                        }
                        type="green"
                    />


                    <StatCard
                        title="Under Monitoring"
                        value={
                            Number(
                                recommendations.MONITOR ||
                                medium
                            ).toLocaleString("en-IN")
                        }
                        description="Medium-risk transactions"
                        icon={
                            <AlertTriangle />
                        }
                        type="yellow"
                    />


                    <StatCard
                        title="High Risk"
                        value={
                            high.toLocaleString("en-IN")
                        }
                        description="Manual review required"
                        icon={
                            <ShieldAlert />
                        }
                        type="red"
                    />

                </section>


                {/* MAIN ANALYTICS */}

                <section className="dashboard-grid">


                    {/* RISK DISTRIBUTION */}

                    <div className="panel">

                        <div className="panel-header">

                            <div>

                                <h3>
                                    Risk Distribution
                                </h3>

                                <p>
                                    Transaction classification
                                    across the portfolio
                                </p>

                            </div>


                            <div className="panel-icon">

                                <TrendingUp
                                    size={19}
                                />

                            </div>

                        </div>


                        {loading ? (

                            <div className="loading">
                                Loading analytics...
                            </div>

                        ) : (

                            <RiskChart
                                data={distribution}
                            />

                        )}

                    </div>


                    {/* AI RISK OVERVIEW */}

                    <div className="panel">

                        <div className="panel-header">

                            <div>

                                <h3>
                                    AI Risk Overview
                                </h3>

                                <p>
                                    Model-generated analysis
                                </p>

                            </div>

                            <div className="ai-badge">
                                AI
                            </div>

                        </div>


                        <div className="risk-score-area">

                            <div className="score-circle">

                                <div>

                                    <strong>
                                        {average.toFixed(2)}
                                    </strong>

                                    <span>
                                        /100
                                    </span>

                                </div>

                            </div>


                            <div className="score-info">

                                <h4>
                                    Average Risk Score
                                </h4>

                                <p>
                                    Overall transaction
                                    portfolio risk
                                </p>

                            </div>

                        </div>


                        <div className="insight-box">

                            <div className="insight-icon">
                                💡
                            </div>

                            <div>

                                <strong>
                                    AI Insight
                                </strong>

                                <p>

                                    The system detected{" "}

                                    <strong>
                                        {high}
                                    </strong>

                                    {" "}high-risk
                                    transactions requiring
                                    manual review.

                                </p>

                            </div>

                        </div>

                    </div>

                </section>


                {/* HIGH RISK TRANSACTIONS */}

                <section className="panel transactions-panel">

                    <div className="panel-header">

                        <div>

                            <h3>
                                High-Risk Transactions
                            </h3>

                            <p>
                                Review transactions
                                flagged by the AI engine
                            </p>

                        </div>


                        <div className="transaction-count">

                            {transactions.length}

                            <span>
                                flagged
                            </span>

                        </div>

                    </div>


                    {loading ? (

                        <div className="loading">
                            Loading transactions...
                        </div>

                    ) : (

                        <TransactionTable
                            transactions={
                                transactions
                            }
                        />

                    )}

                </section>


                {/* FOOTER */}

                <footer>

                    <div>

                        <strong>
                            RiskShield AI
                        </strong>

                        <span>
                            Intelligent Financial Risk
                            Controller
                        </span>

                    </div>

                    <span>
                        ML • FastAPI • React
                    </span>

                </footer>

            </main>

        </div>
    );
};

export default Dashboard;