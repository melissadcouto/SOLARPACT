import React from 'react'
import {createRoot} from 'react-dom/client'
import './index.css'
import {SolarPlanningWorkspace} from './components/generated/SolarPlanningWorkspace'
createRoot(document.getElementById('root')!).render(<SolarPlanningWorkspace/>)
