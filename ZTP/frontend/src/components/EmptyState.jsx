function EmptyState({ title, description }) {
    return (
        <div style={{ padding: "40px 20px", textAlign: "center", border: "1px dashed #ccc", borderRadius: "8px", backgroundColor: "#f9f9f9" }}>
            <p style={{ fontSize: "18px", margin: "0 0 10px 0" }}><strong>{title}</strong></p>
            {description && <p style={{ color: "#666", margin: 0 }}>{description}</p>}
        </div>
    );
}
export default EmptyState;