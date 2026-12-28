import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
oDesktop.AddMessage("", "", 0, "PROJECT: " + oProject.GetName())

oDesign = oProject.SetActiveDesign(oProject.GetTopDesignList()[0])
oDesktop.AddMessage("", "", 0, "ACTIVE DESIGN: " + oDesign.GetName())

# Check far fields setups
ff_module = oDesign.GetModule("FarFieldsSetup")
try:
    ff_setups = ff_module.GetSetups()
    oDesktop.AddMessage("", "", 0, "FAR FIELDS SETUPS: " + str(ff_setups))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "Cannot get FarFieldsSetup: " + str(e))

# Check report module
rep = oDesign.GetModule("ReportSetup")
try:
    reports = rep.GetReportNames()
    oDesktop.AddMessage("", "", 0, "EXISTING REPORTS: " + str(reports))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "Cannot get reports: " + str(e))

# Try creating far fields setup
try:
    ff_module.InsertInfiniteSphereSetup(
        ["NAME:Infinite Sphere1",
         "UseCustomRadiationSurface:=", False,
         "ThetaStart:=", "0deg", "ThetaStop:=", "180deg", "ThetaStep:=", "5deg",
         "PhiStart:=", "0deg", "PhiStop:=", "360deg", "PhiStep:=", "5deg",
         "UseLocalCS:=", False])
    oDesktop.AddMessage("", "", 0, "Created Far Fields setup: Infinite Sphere1")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "Could not create Far Fields setup: " + str(e))

# Check again
try:
    ff_setups = ff_module.GetSetups()
    oDesktop.AddMessage("", "", 0, "FAR FIELDS SETUPS AFTER: " + str(ff_setups))
except:
    pass

oDesktop.AddMessage("", "", 0, "DIAGNOSTIC DONE")
