import {
    CircleHelp,
    ShieldAlert,
} from "lucide-react";

import PageHeader from "../components/PageHeader";
import StatCard from "../components/StatCard";

const LEVELS = [
    {
        level: "LOW",
        type: "green",
        title: "LOW risk — APPROVE",
        description:
            "Low fraud probability. The transaction can be approved automatically.",
    },
    {
        level: "MEDIUM",
        type: "yellow",
        title: "MEDIUM risk — MONITOR",
        description:
            "Some risk indicators are present. Keep the transaction under monitoring.",
    },
    {
        level: "HIGH",
        type: "red",
        title: "HIGH risk — MANUAL_REVIEW",
        description:
            "High fraud probability. Route the transaction to a human reviewer.",
    },
];

const Help = () => {

    return (

        <>

            <PageHeader
                icon={<CircleHelp size={22} />}
                title="Help"
                subtitle="How RiskShield scores and classifies transactions"
            />


            <section className="help-grid">

                {LEVELS.map((item) => (

                    <div className="panel help-card" key={item.level}>

                        <div className="panel-header">

                            <div>
                                <h3>{item.title}</h3>
                                <p>{item.description}</p>
                            </div>

                            <div className="panel-icon">
                                <ShieldAlert size={19} />
                            </div>

                        </div>

                        <StatCard
                            title={item.title}
                            value={item.level}
                            description={item.description}
                            icon={<ShieldAlert />}
                            type={item.type}
                        />

                    </div>

                ))}

            </section>


            <section className="panel transactions-panel">

                <div className="panel-header">

                    <div>
                        <h3>How it works</h3>
                        <p>The dashboard reads everything live from the FastAPI backend</p>
                    </div>

                    <div className="ai-badge">INFO</div>

                </div>

                <ul className="reasons-list">

                    <li>
                        <code>GET /summary</code> — portfolio totals, risk distribution
                        and the daily trend chart.
                    </li>

                    <li>
                        <code>GET /transactions</code> — server-side search, risk-level and
                        recommendation filters, sorting and pagination.
                    </li>

                    <li>
                        <code>GET /high-risk</code> — the review queue shown in Risk Monitor,
                        refreshed every 15 seconds.
                    </li>

                    <li>
                        <code>GET /analytics</code> — breakdowns by channel, device, country
                        and risk-score band.
                    </li>

                    <li>
                        <code>POST /predict</code> — scores a transaction with the trained
                        Random Forest model in real time (AI Analytics page).
                    </li>

                    <li>
                        Pages refresh automatically: Dashboard and Transactions every 30
                        seconds, Risk Monitor every 15 seconds, Analytics every 60 seconds.
                    </li>

                </ul>

            </section>

        </>

    );

};

export default Help;
