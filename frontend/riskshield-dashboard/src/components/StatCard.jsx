const StatCard = ({
    title,
    value,
    description,
    icon,
    type = "blue",
}) => {
    return (
        <div className="stat-card">

            <div className={`stat-icon ${type}`}>
                {icon}
            </div>

            <div className="stat-content">

                <p className="stat-title">
                    {title}
                </p>

                <h2 className="stat-value">
                    {value}
                </h2>

                <span className="stat-description">
                    {description}
                </span>

            </div>

        </div>
    );
};

export default StatCard;