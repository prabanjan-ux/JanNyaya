import React from "react";
import { motion } from "framer-motion";
import { useAppStore } from "../../store/useAppStore";
import styles from "./ChunkExplorer.module.css";

export default function DocumentInsights() {

    const {
        document,
        statistics,
        warnings = [],
    } = useAppStore();

    const readingTime = statistics?.total_words
        ? Math.max(1, Math.ceil(statistics.total_words / 200))
        : 0;

    return (

        <motion.div
            className={styles.container}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
        >

            <header className={styles.header}>
                <h2>Document Insights</h2>
                <p>Everything important about your document.</p>
            </header>

            {/* ---------------- Overview ---------------- */}

            <section className={styles.card}>

                <h3>📄 Overview</h3>

                <div className={styles.grid}>

                    <Info
                        label="File Name"
                        value={document?.file_name || "-"}
                    />

                    <Info
                        label="File Type"
                        value={document?.file_type?.toUpperCase() || "-"}
                    />

                    <Info
                        label="Document Title"
                        value={document?.document_title || "-"}
                    />

                    <Info
                        label="Legal Domain"
                        value={document?.legal_domain || "-"}
                    />

                </div>

            </section>

            {/* ---------------- Warnings ---------------- */}

            <section className={styles.card}>

                <h3>⚠️ Warnings</h3>

                {warnings.length === 0 ? (

                    <div className={styles.success}>
                        ✓ No issues detected
                    </div>

                ) : (

                    warnings.map((warning, index) => (

                        <div
                            key={index}
                            className={styles.warning}
                        >
                            ⚠ {warning}
                        </div>

                    ))

                )}

            </section>

            {/* ---------------- Statistics ---------------- */}

            <section className={styles.card}>

                <h3>📊 Statistics</h3>

                <div className={styles.stats}>

                    <Stat
                        title="Pages"
                        value={statistics?.total_pages || 0}
                    />

                    <Stat
                        title="Words"
                        value={statistics?.total_words || 0}
                    />

                    <Stat
                        title="Characters"
                        value={statistics?.total_characters || 0}
                    />

                    <Stat
                        title="Reading Time"
                        value={`${readingTime} min`}
                    />

                </div>

            </section>

            {/* ---------------- AI Processing ---------------- */}

            <section className={styles.card}>

                <h3>🤖 AI Processing</h3>

                <div className={styles.statusGrid}>

                    <Status label="OCR" />
                    <Status label="Cleaning" />
                    <Status label="Chunking" />
                    <Status label="Enrichment" />
                    <Status label="Simplification" />
                    <Status label="Indexing" />
                    <Status label="Chat Ready" />

                </div>

            </section>

        </motion.div>

    );

}

function Info({ label, value }) {
    return (
        <div className={styles.info}>
            <span>{label}</span>
            <strong>{value}</strong>
        </div>
    );
}

function Stat({ title, value }) {
    return (
        <div className={styles.statCard}>
            <h4>{value}</h4>
            <span>{title}</span>
        </div>
    );
}

function Status({ label }) {
    return (
        <div className={styles.status}>
            <span>✓</span>
            {label}
        </div>
    );
}