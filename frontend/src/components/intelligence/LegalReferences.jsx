import React, { useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import { groupCitations } from './intelligenceUtils'
import styles from './LegalReferences.module.css'

export default function LegalReferences() {
    const { intelligence, selectChunk } = useAppStore()
    const [openTypes, setOpenTypes] = useState(new Set())

    const grouped = useMemo(
        () => groupCitations(intelligence?.citations || []),
        [intelligence]
    )

    const types = Object.keys(grouped)

    if (types.length === 0) return null

    const toggle = (type) => {
        setOpenTypes((prev) => {
            const next = new Set(prev)
            next.has(type) ? next.delete(type) : next.add(type)
            return next
        })
    }

    return (
        <section className={styles.panel}>
            <h3 className={styles.title}>Legal References</h3>

            <div className={styles.cardGrid}>
                {types.map((type) => {
                    const items = grouped[type]
                    const isOpen = openTypes.has(type)
                    return (
                        <div key={type} className={styles.card}>
                            <button className={styles.cardHeader} onClick={() => toggle(type)}>
                                <span className={styles.cardType}>{type}</span>
                                <span className={styles.cardCount}>{items.length}</span>
                            </button>

                            <AnimatePresence>
                                {isOpen && (
                                    <motion.ul
                                        initial={{ height: 0, opacity: 0 }}
                                        animate={{ height: 'auto', opacity: 1 }}
                                        exit={{ height: 0, opacity: 0 }}
                                        transition={{ duration: 0.22 }}
                                        className={styles.itemList}
                                    >
                                        {items.map((item, index) => (
                                            <li key={`${item.value}-${index}`}>
                                                <button
                                                    className={styles.itemBtn}
                                                    onClick={() => item.chunk_id && selectChunk(item.chunk_id)}
                                                >
                                                    {item.value}
                                                </button>
                                            </li>
                                        ))}
                                    </motion.ul>
                                )}
                            </AnimatePresence>
                        </div>
                    )
                })}
            </div>
        </section>
    )
}
