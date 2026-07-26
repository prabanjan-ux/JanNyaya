import React from 'react'
import { motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import styles from './DocumentOverview.module.css'

export default function DocumentOverview() {
    const { document, statistics, warnings = [] } = useAppStore()

    const readingTime = statistics?.total_words
        ? Math.max(1, Math.ceil(statistics.total_words / 200))
        : 0

    return (
        <section className={styles.panel}>
            <div className={styles.topRow}>
                <div className={styles.infoBlock}>
                    <Info label="File Name" value={document?.file_name} />
                    <Info label="File Type" value={document?.file_type?.toUpperCase()} />
                    <Info label="Document Title" value={document?.document_title} />
                    <Info label="Legal Domain" value={document?.legal_domain} />
                </div>

                <div className={styles.statRow}>
                    <Stat title="Pages" value={statistics?.total_pages || 0} />
                    <Stat title="Words" value={statistics?.total_words || 0} />
                    <Stat title="Characters" value={statistics?.total_characters || 0} />
                    <Stat title="Reading Time" value={`${readingTime} min`} />
                </div>
            </div>

            <div className={styles.warningsBlock}>
                <span className={styles.warningsLabel}>Processing Warnings</span>
                {warnings.length === 0 ? (
                    <div className={styles.success}>
                        <CheckIcon /> No issues detected during extraction or enrichment
                    </div>
                ) : (
                    <div className={styles.warningList}>
                        {warnings.map((warning, index) => (
                            <motion.div
                                key={index}
                                className={styles.warning}
                                initial={{ opacity: 0, y: 4 }}
                                animate={{ opacity: 1, y: 0 }}
                                transition={{ delay: index * 0.04 }}
                            >
                                <AlertIcon />
                                <span>{warning}</span>
                            </motion.div>
                        ))}
                    </div>
                )}
            </div>
        </section>
    )
}

function Info({ label, value }) {
    return (
        <div className={styles.info}>
            <span>{label}</span>
            <strong>{value || '-'}</strong>
        </div>
    )
}

function Stat({ title, value }) {
    return (
        <div className={styles.statCard}>
            <strong>{value}</strong>
            <span>{title}</span>
        </div>
    )
}

function CheckIcon() {
    return <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="20 6 9 17 4 12" /></svg>
}

function AlertIcon() {
    return <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" /><line x1="12" y1="9" x2="12" y2="13" /><line x1="12" y1="17" x2="12.01" y2="17" /></svg>
}
