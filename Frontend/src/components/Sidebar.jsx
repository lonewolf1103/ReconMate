import { NavLink } from "react-router-dom"
import {LayoutDashboard, Upload, FileText} from "lucide-react"

const navigation = [
    {
        name:"Overview",
        path:"/",
        icon: LayoutDashboard
    },
    {
        name:"Upload Files",
        path:"/upload",
        icon: Upload
    },
    {
        name:"Invoices",
        path:"/invoices",
        icon: FileText
    }
]

const Sidebar = () => {
  return (
    <aside>
        
    </aside>
  )
}

export default Sidebar