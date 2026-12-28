import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oDesktop.AddMessage("", "", 0, "=== STEP 1: List ALL oDesign methods ===")
methods = [m for m in dir(oDesign) if not m.startswith('_')]
oDesktop.AddMessage("", "", 0, "  Methods: " + ", ".join(methods))

oDesktop.AddMessage("", "", 0, "=== STEP 2: Try InsertInfiniteSphere ===")
try:
    sphere_data = [
        "NAME:InfiniteSphere1",
        "UseLocalCS:=", False,
        ["NAME:Theta",
            "Start:=", "0deg",
            "Stop:=", "180deg",
            "Step:=", "5deg"
        ],
        ["NAME:Phi",
            "Start:=", "0deg",
            "Stop:=", "360deg",
            "Step:=", "5deg"
        ]
    ]
    oDesign.InsertInfiniteSphere(sphere_data)
    oDesktop.AddMessage("", "", 0, "  OK: InsertInfiniteSphere succeeded!")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  InsertInfiniteSphere error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 3: Try InsertFarFieldSetup ===")
try:
    oDesign.InsertFarFieldSetup(sphere_data)
    oDesktop.AddMessage("", "", 0, "  OK: InsertFarFieldSetup succeeded!")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  InsertFarFieldSetup error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 4: Try CreateInfiniteSphere ===")
try:
    oDesign.CreateInfiniteSphere(sphere_data)
    oDesktop.AddMessage("", "", 0, "  OK: CreateInfiniteSphere succeeded!")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  CreateInfiniteSphere error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 5: Check BoundarySetup for far field methods ===")
try:
    oBoundary = oDesign.GetModule("BoundarySetup")
    ff_methods = [m for m in dir(oBoundary) if 'far' in m.lower() or 'sphere' in m.lower() or 'radiation' in m.lower() or 'infinite' in m.lower()]
    oDesktop.AddMessage("", "", 0, "  Far field methods: " + ", ".join(ff_methods))
    
    # Try AssignFarFieldSphere
    try:
        oBoundary.AssignFarFieldSphere(sphere_data)
        oDesktop.AddMessage("", "", 0, "  OK: AssignFarFieldSphere succeeded!")
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  AssignFarFieldSphere error: " + str(e))
        
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  BoundarySetup error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 6: Try Radiation module methods ===")
try:
    # Maybe radiation is part of BoundarySetup
    oBoundary = oDesign.GetModule("BoundarySetup")
    all_methods = [m for m in dir(oBoundary) if not m.startswith('_')]
    oDesktop.AddMessage("", "", 0, "  All BoundarySetup methods: " + ", ".join(all_methods))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 7: Check GetModule list ===")
# Try common module names
module_tests = ["FarField", "InfiniteSphere", "RadiationSetup", "FFSetup", "Antenna", "Pattern"]
for mname in module_tests:
    try:
        mod = oDesign.GetModule(mname)
        oDesktop.AddMessage("", "", 0, "  OK: " + mname)
    except:
        pass

oDesktop.AddMessage("", "", 0, "=== DONE ===")
