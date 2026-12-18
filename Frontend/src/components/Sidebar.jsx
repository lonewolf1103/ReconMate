import { NavLink } from "react-router-dom"
import {LayoutDashboard, Upload, FileText, CreditCard, Bot} from "lucide-react"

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
    },
    {
        name:"Payments",
        path:"/payments",
        icon: CreditCard
    },
    {
        name:"Assistant",
        path:"/assistant",
        icon: Bot
    }
]

const Sidebar = () => {
  return (
    <aside className="flex flex-col w-64 min-h-screen bg-[#0B1B32] border-r border-slate-700/40 p-6">
        {/* Branding Section */}
        <div className="mb-10 flex items-center gap-3 px-2">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 shadow-lg shadow-blue-600/30">
                <LayoutDashboard size={22} />
            </div>

            <div>
                <h1 className="text-lg tracking-wide text-white font-bold"> ReconMate</h1>
                <p className="text-xs text-slate-400"> Smart Reconciliation </p>
            </div>
        </div>

        {/* Navigation Section */}
        <div className="mb-4 px-3 text-xs font-semibold uppercase tracking-widest text-slate-500">
            Workspace
        </div>

        <nav className="flex flex-col gap-2">
            {
                navigation.map((item)=>{
                    const Icon = item.icon

                    return(
                        <NavLink
                        end={item.path === "/"}
                            className={({isActive})=>
                            isActive ? "flex items-center gap-3 rounded-lg px-3 py-3 transition-colors bg-blue-600 text-white" : "flex items-center gap-3 rounded-lg px-3 py-3 transition-colors text-slate-400 hover:bg-slate-800 hover:text-white"
                            }
                        key={item.path} to={item.path}>
                            <Icon size={20} />
                            <span className="text-sm font-medium">
                                {item.name}
                            </span>
                        </NavLink>
                    )
                })
            }
        </nav>
    </aside>
  )
}

export default Sidebar