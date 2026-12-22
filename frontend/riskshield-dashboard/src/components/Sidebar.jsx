import {
    LayoutDashboard,
    ArrowLeftRight,
    ShieldAlert,
    Settings,
    CircleHelp,
    Activity,
} from "lucide-react";

const MAIN_NAV = [
    {
        id: "dashboard",
        label: "Dashboard",
        icon: LayoutDashboard,
    },
    {
        id: "transactions",
        label: "Transactions",
        icon: ArrowLeftRight,
    },
    {
        id: "monitor",
        label: "Risk Monitor",
        icon: ShieldAlert,
    },
    {
        id: "analytics",
        label: "AI Analytics",
        icon: Activity,
    },
];

const SYSTEM_NAV = [
    {
        id: "settings",
        label: "Settings",
        icon: Settings,
    },
    {
        id: "help",
        label: "Help",
        icon: CircleHelp,
    },
];

const Sidebar = ({
    page = "dashboard",
    onNavigate = () => {},
    online = true,
}) => {

    const renderItem = (item) => {

        const Icon = item.icon;

        return (
            <button
                key={item.id}
                type="button"
                className={`nav-item ${page === item.id ? "active" : ""}`}
                onClick={() => onNavigate(item.id)}
                aria-current={page === item.id ? "page" : undefined}
            >

                <Icon size={19} />

                <span>
                    {item.label}
                </span>

            </button>
        );

    };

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
                {MAIN_NAV.map(renderItem)}
            </nav>


            <div className="sidebar-spacer"></div>


            <div className="menu-title">
                SYSTEM
            </div>


            <nav>
                {SYSTEM_NAV.map(renderItem)}
            </nav>


            <div className="engine-status">

                <div
                    className={`status-indicator ${online ? "" : "offline"}`}
                ></div>

                <div>

                    <strong>
                        AI Engine
                    </strong>

                    <span>
                        {online ? "Operational" : "Offline"}
                    </span>

                </div>

            </div>

        </aside>

    );

};

export default Sidebar;
