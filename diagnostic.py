import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
oDesktop.AddMessage("", "", 0, "PROJECT: " + oProject.GetName())

designs = oProject.GetTopDesignList()
oDesktop.AddMessage("", "", 0, "NUMBER OF DESIGNS: " + str(len(designs)))
oDesign = oProject.SetActiveDesign(designs[0])
oDesktop.AddMessage("", "", 0, "ACTIVE DESIGN: " + oDesign.GetName())

# List all variables
dm = oDesign.GetDefinitionManager()
lv = dm.GetLocalVariableTable()
oDesktop.AddMessage("", "", 0, "LOCAL VARIABLES:")
for v in lv:
    oDesktop.AddMessage("", "", 0, "  " + str(v))

# List all setups and sweeps
setup_module = oDesign.GetModule("AnalysisSetup")
setups = setup_module.GetSetups()
oDesktop.AddMessage("", "", 0, "SETUPS:")
for s in setups:
    sweeps = setup_module.GetSweeps(s)
    oDesktop.AddMessage("", "", 0, "  Setup: " + s + " -> Sweeps: " + str(sweeps))

# List all solutions/reports
rep = oDesign.GetModule("ReportSetup")
oDesktop.AddMessage("", "", 0, "DONE - Check Messages panel for variable and setup names")
