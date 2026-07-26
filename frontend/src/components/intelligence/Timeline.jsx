import React, { useMemo, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import { formatDate } from './intelligenceUtils'
import styles from './Timeline.module.css'

export default function Timeline() {
    const { timeline, selectedTimelineEventId, selectTimelineEvent, selectChunk } = useAppStore()
    const [expandedId, setExpandedId] = useState(null)

    const sortedEvents = useMemo(() => {
        return [...(timeline || [])]
            .map((event, index) => ({ ...event, _id: `${event.chunk_id ?? 'evt'}-${index}` }))
            .sort((a, b) => new Date(a.date) - new Date(b.date))
    }, [timeline])

    const handleClick = (event) => {
        const isSame = expandedId === event._id
        setExpandedId(isSame ? null : event._id)
        if (isSame) {
            selectTimelineEvent(null, [])
            return
        }
        selectTimelineEvent(event._id, event.entities || [])
        if (event.chunk_id) selectChunk(event.chunk_id)
    }

    if (sortedEvents.length === 0) {
        return (
            <section className={styles.panel}>
                <h3 className={styles.title}>Timeline</h3>
                <p className={styles.empty}>No dated events were extracted from this document.</p>
            </section>
        )
    }

    return (
        <section className={styles.panel}>
            <h3 className={styles.title}>Timeline</h3>
            <div className={styles.track}>
                {sortedEvents.map((event, i) => {
                    const isActive = event._id === (expandedId || selectedTimelineEventId)
                    return (
                        <motion.div
                            key={event._id}
                            className={styles.eventRow}
                            initial={{ opacity: 0, x: -8 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: i * 0.03, duration: 0.25 }}
                        >
                            <div className={styles.rail}>
                                <span className={`${styles.dot} ${isActive ? styles.dotActive : ''}`} />
                                {i < sortedEvents.length - 1 && <span className={styles.line} />}
                            </div>

                            <button
                                className={`${styles.eventCard} ${isActive ? styles.eventCardActive : ''}`}
                                onClick={() => handleClick(event)}
                            >
                                <span className={styles.eventDate}>{formatDate(event.date)}</span>
                                <span className={styles.eventTitle}>{event.title}</span>

                                <AnimatePresence>
                                    {isActive && (
                                        <motion.div
                                            className={styles.eventDetail}
                                            initial={{ opacity: 0, height: 0 }}
                                            animate={{ opacity: 1, height: 'auto' }}
                                            exit={{ opacity: 0, height: 0 }}
                                            transition={{ duration: 0.25 }}
                                        >
                                            {event.description && <p>{event.description}</p>}
                                            {event.relationship && (
                                                <span className={styles.relTag}>{event.relationship}</span>
                                            )}
                                            {event.entities?.length > 0 && (
                                                <div className={styles.entityTags}>
                                                    {event.entities.map((ent) => (
                                                        <span key={ent} className={styles.entityTag}>{ent}</span>
                                                    ))}
                                                </div>
                                            )}
                                        </motion.div>
                                    )}
                                </AnimatePresence>
                            </button>
                        </motion.div>
                    )
                })}
            </div>
        </section>
    )
}
