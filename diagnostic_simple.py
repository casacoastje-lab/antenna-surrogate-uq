import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
oDesktop.AddMessage("", "", 0, "PROJECT: " + oProject.GetName())

designs = oProject.GetTopDesignList()
oDesktop.AddMessage("", "", 0, "NUMBER OF DESIGNS: " + str(len(designs)))
oDesign = oProject.SetActiveDesign(designs[0])
oDesktop.AddMessage("", "", 0, "ACTIVE DESIGN: " + oDesign.GetName())

# List variables using GetVariables if available
try:
    vars_list = oDesign.GetVariables()
    oDesktop.AddMessage("", "", 0, "VARIABLES COUNT: " + str(len(vars_list)))
    for v in vars_list:
        oDesktop.AddMessage("", "", 0, "  VAR: " + str(v))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "Cannot list variables: " + str(e))

# List setups and sweeps
setup_module = oDesign.GetModule("AnalysisSetup")
setups = setup_module.GetSetups()
oDesktop.AddMessage("", "", 0, "NUMBER OF SETUPS: " + str(len(setups)))
for s in setups:
    sweeps = setup_module.GetSweeps(s)
    oDesktop.AddMessage("", "", 0, "SETUP: " + s)
    oDesktop.AddMessage("", "", 0, "  SWEEPS: " + str(sweeps))

oDesktop.AddMessage("", "", 0, "DIAGNOSTIC DONE")
