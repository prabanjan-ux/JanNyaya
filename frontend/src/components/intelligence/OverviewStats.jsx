import React, { useMemo } from 'react'
import { motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import { groupEntities } from './intelligenceUtils'
import styles from './OverviewStats.module.css'

export default function OverviewStats() {
    const { intelligence, relationships, timeline, graph } = useAppStore()

    const grouped = useMemo(
        () => groupEntities(intelligence?.entities || []),
        [intelligence]
    )

    const stats = [
        { label: 'People', value: grouped.People?.length || 0, icon: <PersonIcon /> },
        { label: 'Organizations', value: grouped.Organizations?.length || 0, icon: <OrgIcon /> },
        { label: 'Courts', value: grouped.Courts?.length || 0, icon: <CourtIcon /> },
        { label: 'Locations', value: grouped.Locations?.length || 0, icon: <PinIcon /> },
        { label: 'Relationships', value: relationships?.length || 0, icon: <LinkIcon /> },
        { label: 'Timeline Events', value: timeline?.length || 0, icon: <ClockIcon /> },
        { label: 'Money Mentions', value: intelligence?.money?.length || 0, icon: <CoinIcon /> },
        { label: 'Citations', value: intelligence?.citations?.length || 0, icon: <BookIcon /> },
        { label: 'Case Numbers', value: intelligence?.case_numbers?.length || 0, icon: <HashIcon /> },
    ]

    return (
        <div className={styles.grid}>
            {stats.map((stat, i) => (
                <motion.div
                    key={stat.label}
                    className={styles.card}
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3, delay: i * 0.03 }}
                    whileHover={{ y: -2 }}
                >
                    <span className={styles.icon}>{stat.icon}</span>
                    <div>
                        <strong className={styles.value}>{stat.value}</strong>
                        <span className={styles.label}>{stat.label}</span>
                    </div>
                </motion.div>
            ))}
        </div>
    )
}

function iconProps() {
    return { width: 15, height: 15, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.8 }
}

function PersonIcon() { return <svg {...iconProps()}><circle cx="12" cy="8" r="4" /><path d="M4 21c0-4 4-6 8-6s8 2 8 6" /></svg> }
function OrgIcon() { return <svg {...iconProps()}><rect x="4" y="3" width="16" height="18" /><line x1="8" y1="7" x2="8" y2="7.01" /><line x1="12" y1="7" x2="12" y2="7.01" /><line x1="16" y1="7" x2="16" y2="7.01" /><line x1="8" y1="11" x2="8" y2="11.01" /><line x1="12" y1="11" x2="12" y2="11.01" /><line x1="16" y1="11" x2="16" y2="11.01" /></svg> }
function CourtIcon() { return <svg {...iconProps()}><path d="M12 3v18M3 9l9-6 9 6M5 20h14M8 12l-3 6h6l-3-6zM16 12l-3 6h6l-3-6z" /></svg> }
function PinIcon() { return <svg {...iconProps()}><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" /><circle cx="12" cy="10" r="3" /></svg> }
function LinkIcon() { return <svg {...iconProps()}><path d="M10 13a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1" /><path d="M14 11a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1" /></svg> }
function ClockIcon() { return <svg {...iconProps()}><circle cx="12" cy="12" r="9" /><polyline points="12 7 12 12 15.5 14" /></svg> }
function CoinIcon() { return <svg {...iconProps()}><circle cx="12" cy="12" r="9" /><path d="M9.5 15.5c.5.6 1.4 1 2.5 1 1.7 0 3-.9 3-2s-1.3-1.7-3-2-3-.9-3-2 1.3-2 3-2c1.1 0 2 .4 2.5 1" /></svg> }
function BookIcon() { return <svg {...iconProps()}><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" /><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" /></svg> }
function HashIcon() { return <svg {...iconProps()}><line x1="4" y1="9" x2="20" y2="9" /><line x1="4" y1="15" x2="20" y2="15" /><line x1="10" y1="3" x2="8" y2="21" /><line x1="16" y1="3" x2="14" y2="21" /></svg> }
