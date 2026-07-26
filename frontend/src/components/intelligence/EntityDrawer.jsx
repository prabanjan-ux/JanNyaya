import React, { useMemo } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import { getEntityColor, formatDate } from './intelligenceUtils'
import styles from './EntityDrawer.module.css'

export default function EntityDrawer() {
    const {
        entityDrawerOpen,
        closeEntityDrawer,
        selectedEntityId,
        selectedEntityType,
        intelligence,
        relationships,
        timeline,
        chunks,
        selectedChunkId,
        selectChunk,
    } = useAppStore()

    const entityLabel = useMemo(() => {
        if (!selectedEntityId) return null
        const parts = selectedEntityId.split('-')
        return parts.length > 1 ? parts.slice(1, -1).join('-') || parts[1] : selectedEntityId
    }, [selectedEntityId])

    const entityRecord = useMemo(() => {
        return (intelligence?.entities || []).find(
            (e) => `${e.label}-${e.text}` === `${selectedEntityType}-${entityLabel}`
        )
    }, [intelligence, selectedEntityType, entityLabel])

    const relatedRelationships = useMemo(() => {
        if (!entityLabel) return []
        return (relationships || []).filter(
            (r) => r.source === entityLabel || r.target === entityLabel
        )
    }, [relationships, entityLabel])

    const relatedEvents = useMemo(() => {
        if (!entityLabel) return []
        return (timeline || []).filter((event) => event.entities?.includes(entityLabel))
    }, [timeline, entityLabel])

    const sourceChunk = useMemo(() => {
        const chunkId = entityRecord?.chunk_id || selectedChunkId
        return (chunks || []).find((c) => c.chunk_id === chunkId)
    }, [entityRecord, selectedChunkId, chunks])

    return (
        <AnimatePresence>
            {entityDrawerOpen && (
                <>
                    <motion.div
                        className={styles.backdrop}
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        onClick={closeEntityDrawer}
                    />
                    <motion.aside
                        className={styles.drawer}
                        initial={{ x: '100%' }}
                        animate={{ x: 0 }}
                        exit={{ x: '100%' }}
                        transition={{ type: 'spring', damping: 28, stiffness: 300 }}
                    >
                        <div className={styles.header}>
                            <div>
                                <span
                                    className={styles.typeTag}
                                    style={{ color: getEntityColor(selectedEntityType), borderColor: getEntityColor(selectedEntityType) }}
                                >
                                    {selectedEntityType || 'Entity'}
                                </span>
                                <h2 className={styles.title}>{entityLabel || 'Selected item'}</h2>
                            </div>
                            <button className={styles.closeBtn} onClick={closeEntityDrawer}>
                                <CloseIcon />
                            </button>
                        </div>

                        {entityRecord?.confidence != null && (
                            <div className={styles.confidenceRow}>
                                <span>Confidence</span>
                                <div className={styles.confidenceTrack}>
                                    <div
                                        className={styles.confidenceFill}
                                        style={{ width: `${Math.round(entityRecord.confidence * 100)}%` }}
                                    />
                                </div>
                                <span>{Math.round(entityRecord.confidence * 100)}%</span>
                            </div>
                        )}

                        <section className={styles.section}>
                            <h3>Relationships ({relatedRelationships.length})</h3>
                            {relatedRelationships.length === 0 ? (
                                <p className={styles.emptyText}>No mapped relationships.</p>
                            ) : (
                                <div className={styles.list}>
                                    {relatedRelationships.map((rel, i) => (
                                        <div key={i} className={styles.relItem}>
                                            <span>{rel.source}</span>
                                            <span className={styles.relLabel}>{rel.relation}</span>
                                            <span>{rel.target}</span>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </section>

                        <section className={styles.section}>
                            <h3>Related Timeline Events ({relatedEvents.length})</h3>
                            {relatedEvents.length === 0 ? (
                                <p className={styles.emptyText}>No related events found.</p>
                            ) : (
                                <div className={styles.list}>
                                    {relatedEvents.map((event, i) => (
                                        <div key={i} className={styles.eventItem}>
                                            <span className={styles.eventDate}>{formatDate(event.date)}</span>
                                            <span>{event.title}</span>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </section>

                        <section className={styles.section}>
                            <h3>Source Passage</h3>
                            {sourceChunk ? (
                                <>
                                    <p className={styles.sourceText}>
                                        {sourceChunk.text?.slice(0, 320)}
                                        {sourceChunk.text?.length > 320 ? '...' : ''}
                                    </p>
                                    <button
                                        className={styles.jumpBtn}
                                        onClick={() => {
                                            selectChunk(sourceChunk.chunk_id)
                                            closeEntityDrawer()
                                        }}
                                    >
                                        Jump to document
                                    </button>
                                </>
                            ) : (
                                <p className={styles.emptyText}>Source passage unavailable.</p>
                            )}
                        </section>
                    </motion.aside>
                </>
            )}
        </AnimatePresence>
    )
}

function CloseIcon() {
    return <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" /></svg>
}
