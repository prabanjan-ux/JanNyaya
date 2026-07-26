import React, { useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import { groupEntities } from './intelligenceUtils'
import styles from './EntityExplorer.module.css'

const GROUP_ORDER = ['People', 'Organizations', 'Courts', 'Locations', 'Laws', 'Other']

export default function EntityExplorer() {
    const { intelligence, selectedEntityId, selectEntity, selectChunk } = useAppStore()
    const [openGroups, setOpenGroups] = useState(new Set(['People']))

    const grouped = useMemo(
        () => groupEntities(intelligence?.entities || []),
        [intelligence]
    )

    const toggleGroup = (group) => {
        setOpenGroups((prev) => {
            const next = new Set(prev)
            next.has(group) ? next.delete(group) : next.add(group)
            return next
        })
    }

    const handleSelect = (entity, index) => {
        selectEntity(`${entity.label}-${entity.text}-${index}`, entity.label, [entity.text])
        if (entity.chunk_id) selectChunk(entity.chunk_id)
    }

    const availableGroups = GROUP_ORDER.filter((g) => grouped[g]?.length)

    if (availableGroups.length === 0) {
        return null
    }

    return (
        <section className={styles.panel}>
            <h3 className={styles.title}>Entity Explorer</h3>

            <div className={styles.groupList}>
                {availableGroups.map((group) => {
                    const items = grouped[group]
                    const isOpen = openGroups.has(group)
                    return (
                        <div key={group} className={styles.group}>
                            <button className={styles.groupHeader} onClick={() => toggleGroup(group)}>
                                <span>{group}</span>
                                <span className={styles.count}>{items.length}</span>
                                <ChevronIcon open={isOpen} />
                            </button>

                            <AnimatePresence>
                                {isOpen && (
                                    <motion.div
                                        initial={{ height: 0, opacity: 0 }}
                                        animate={{ height: 'auto', opacity: 1 }}
                                        exit={{ height: 0, opacity: 0 }}
                                        transition={{ duration: 0.25 }}
                                        className={styles.chipWrap}
                                    >
                                        {items.map((entity, index) => {
                                            const id = `${entity.label}-${entity.text}-${index}`
                                            return (
                                                <button
                                                    key={id}
                                                    className={`${styles.entityChip} ${selectedEntityId === id ? styles.entityChipActive : ''}`}
                                                    onClick={() => handleSelect(entity, index)}
                                                >
                                                    {entity.text}
                                                    {entity.confidence != null && (
                                                        <span className={styles.confidence}>
                                                            {Math.round(entity.confidence * 100)}%
                                                        </span>
                                                    )}
                                                </button>
                                            )
                                        })}
                                    </motion.div>
                                )}
                            </AnimatePresence>
                        </div>
                    )
                })}
            </div>
        </section>
    )
}

function ChevronIcon({ open }) {
    return (
        <svg
            width="13"
            height="13"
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
