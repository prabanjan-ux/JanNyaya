import React from 'react'
import { motion } from 'framer-motion'
import { useAppStore } from '../../store/useAppStore'
import DocumentOverview from './DocumentOverview'
import OverviewStats from './OverviewStats'
import KnowledgeGraph from './KnowledgeGraph'
import Timeline from './Timeline'
import AIInsights from './AIInsights'
import EntityExplorer from './EntityExplorer'
import RelationshipExplorer from './RelationshipExplorer'
import LegalReferences from './LegalReferences'
import DocumentExplorer from './DocumentExplorer'
import EntityDrawer from './EntityDrawer'
import styles from './IntelligenceWorkspace.module.css'

const sectionMotion = {
    initial: { opacity: 0, y: 16 },
    animate: { opacity: 1, y: 0 },
}

export default function IntelligenceWorkspace() {
    const { intelligence, graph } = useAppStore()

    const hasIntelligence =
        intelligence &&
        ((graph?.nodes?.length || 0) > 0 || (intelligence.entities?.length || 0) > 0)

    if (!hasIntelligence) {
        return (
            <div className={styles.empty}>
                <h3>No intelligence extracted yet</h3>
                <p>
                    This document did not yield structured entities, relationships,
                    or timeline data to explore.
                </p>
            </div>
        )
    }

    return (
        <motion.div
            className={styles.workspace}
            initial="initial"
            animate="animate"
            transition={{ staggerChildren: 0.06 }}
        >
            <motion.header {...sectionMotion} transition={{ duration: 0.35 }} className={styles.header}>
                <h2>Intelligence Workspace</h2>
                <p>Explore the people, provisions, and events inside this document.</p>
            </motion.header>

            <motion.div {...sectionMotion} transition={{ duration: 0.35, delay: 0.03 }}>
                <DocumentOverview />
            </motion.div>

            <motion.div {...sectionMotion} transition={{ duration: 0.35, delay: 0.045 }}>
                <OverviewStats />
            </motion.div>

            <motion.div
                {...sectionMotion}
                transition={{ duration: 0.4, delay: 0.06 }}
                className={styles.heroRow}
            >
                <Timeline />
                <KnowledgeGraph />
            </motion.div>

            <motion.div {...sectionMotion} transition={{ duration: 0.35, delay: 0.09 }}>
                <AIInsights />
            </motion.div>

            <motion.div {...sectionMotion} transition={{ duration: 0.35, delay: 0.12 }}>
                <EntityExplorer />
            </motion.div>

            <motion.div {...sectionMotion} transition={{ duration: 0.35, delay: 0.15 }}>
                <RelationshipExplorer />
            </motion.div>

            <motion.div {...sectionMotion} transition={{ duration: 0.35, delay: 0.18 }}>
                <LegalReferences />
            </motion.div>

            <motion.div {...sectionMotion} transition={{ duration: 0.35, delay: 0.21 }}>
                <DocumentExplorer />
            </motion.div>

            <EntityDrawer />
        </motion.div>
    )
}
