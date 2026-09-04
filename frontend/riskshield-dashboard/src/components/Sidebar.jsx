import {
    LayoutDashboard,
    ArrowLeftRight,
    ShieldAlert,
    Settings,
    CircleHelp,
    Activity,
} from "lucide-react";

const Sidebar = () => {

    return (
        <aside className="sidebar">

            <div className="brand">

                <div className="brand-logo">
                    RS
                </div>

                <div>
                    <h2>RiskShield</h2>
                    <span>AI Finance Controller</span>
                </div>

            </div>


            <div className="menu-title">
                MAIN MENU
            </div>


            <nav>

                <div className="nav-item active">

                    <LayoutDashboard size={19} />

                    <span>
                        Dashboard
                    </span>

                </div>


                <div className="nav-item">

                    <ArrowLeftRight size={19} />

                    <span>
                        Transactions
                    </span>

                </div>


                <div className="nav-item">

                    <ShieldAlert size={19} />

                    <span>
                        Risk Monitor
                    </span>

                </div>


                <div className="nav-item">

                    <Activity size={19} />

                    <span>
                        AI Analytics
                    </span>

                </div>

            </nav>


            <div className="sidebar-spacer"></div>


            <div className="menu-title">
                SYSTEM
            </div>


            <div className="nav-item">

                <Settings size={19} />

                <span>
                    Settings
                </span>

            </div>


            <div className="nav-item">

                <CircleHelp size={19} />

                <span>
                    Help
                </span>

            </div>


            <div className="engine-status">

                <div className="status-indicator"></div>

                <div>

                    <strong>
                        AI Engine
                    </strong>

                    <span>
                        Operational
                    </span>

                </div>

            </div>

        </aside>
    );
};

export default Sidebar;