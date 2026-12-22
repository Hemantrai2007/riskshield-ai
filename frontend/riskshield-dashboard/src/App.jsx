import { useState } from "react";

import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import Transactions from "./pages/Transactions";
import RiskMonitor from "./pages/RiskMonitor";
import Analytics from "./pages/Analytics";
import Settings from "./pages/Settings";
import Help from "./pages/Help";

const PAGES = {
    dashboard: Dashboard,
    transactions: Transactions,
    monitor: RiskMonitor,
    analytics: Analytics,
    settings: Settings,
    help: Help,
};

function App() {

    const [page, setPage] = useState("dashboard");
    const [online, setOnline] = useState(true);

    const Page = PAGES[page] || Dashboard;

    return (

        <div className="app">

            <Sidebar
                page={page}
                onNavigate={setPage}
                online={online}
            />

            <main className="main">

                <Page onConnectionChange={setOnline} />

            </main>

        </div>

    );

}

export default App;
