import { RefreshCw } from "lucide-react";

const PageHeader = ({
    icon,
    title,
    subtitle,
    loading,
    updatedAt,
    onRefresh,
}) => {

    return (
        <header className="topbar">

            <div>

                <div className="title-row">

                    <div className="title-icon">
                        {icon}
                    </div>

                    <div>

                        <h1>{title}</h1>

                        <p>{subtitle}</p>

                    </div>

                </div>

            </div>

            <div className="header-right">

                {updatedAt && (
                    <span className="updated-at">
                        Updated{" "}
                        {updatedAt.toLocaleTimeString("en-IN", {
                            hour: "2-digit",
                            minute: "2-digit",
                            second: "2-digit",
                        })}
                    </span>
                )}

                <div className="system-status">

                    <span className="status-dot"></span>

                    System Online

                </div>

                {onRefresh && (
                    <button
                        className="refresh-btn"
                        onClick={onRefresh}
                        disabled={loading}
                    >

                        <RefreshCw
                            size={16}
                            className={loading ? "spin" : ""}
                        />

                        Refresh

                    </button>
                )}

            </div>

        </header>
    );

};

export default PageHeader;
