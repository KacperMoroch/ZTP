function StatusBadge({ status }) {
    let bgColor = "#ccc";
    let color = "#000";

    if (status === "COMPLETED") {
        bgColor = "#d4edda";
        color = "#155724";
    } else if (status === "PENDING") {
        bgColor = "#fff3cd";
        color = "#856404";
    } else if (status === "CANCELLED") {
        bgColor = "#f8d7da";
        color = "#721c24";
    }

    return (
        <span style={{
            backgroundColor: bgColor,
            color: color,
            padding: "5px 10px",
            borderRadius: "15px",
            fontSize: "12px",
            fontWeight: "bold"
        }}>
            {status}
        </span>
    );
}

export default StatusBadge;