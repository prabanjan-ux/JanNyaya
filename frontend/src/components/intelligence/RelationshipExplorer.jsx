import React, { useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import styles from './RelationshipExplorer.module.css'

export default function RelationshipExplorer() {
    const { relationships, selectEntity, selectChunk } = useAppStore()
    const [expanded, setExpanded] = useState(false)

    if (!relationships || relationships.length === 0) return null

    const handleSelect = (rel, index) => {
        selectEntity(`rel-${index}`, 'relationship', [rel.source, rel.target])
        if (rel.chunk_id) selectChunk(rel.chunk_id)
    }

    return (
        <section className={styles.panel}>
            <button className={styles.toggle} onClick={() => setExpanded((v) => !v)}>
                <div>
                    <h3>Relationship Explorer</h3>
                    <span className={styles.subtitle}>{relationships.length} relationships detected</span>
                </div>
                <ChevronIcon open={expanded} />
            </button>

            <AnimatePresence>
                {expanded && (
                    <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: 'auto', opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.3 }}
                        className={styles.list}
                    >
                        {relationships.map((rel, index) => (
                            <button
                                key={`${rel.source}-${rel.relation}-${rel.target}-${index}`}
                                className={styles.relCard}
                                onClick={() => handleSelect(rel, index)}
                            >
                                <div className={styles.triple}>
                                    <span className={styles.entity}>{rel.source}</span>
                                    <span className={styles.relation}>{rel.relation}</span>
                                    <span className={styles.entity}>{rel.target}</span>
                                </div>
                                {rel.evidence && <p className={styles.evidence}>&ldquo;{rel.evidence}&rdquo;</p>}
                                {rel.confidence != null && (
                                    <div className={styles.confidenceBar}>
                                        <div
                                            className={styles.confidenceFill}
                                            style={{ width: `${Math.round(rel.confidence * 100)}%` }}
                                        />
                                    </div>
                                )}
                            </button>
                        ))}
                    </motion.div>
                )}
            </AnimatePresence>
        </section>
    )
}

function ChevronIcon({ open }) {
    return (
        <svg
            width="15"
            height="15"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            style={{ transform: open ? 'rotate(180deg)' : 'none', transition: 'transform 200ms' }}
        >
            <polyline points="6 9 12 15 18 9" />
        </svg>
    )
}
