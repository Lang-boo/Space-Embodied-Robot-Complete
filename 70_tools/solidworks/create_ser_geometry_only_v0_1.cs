using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Xml;
using SolidWorks.Interop.sldworks;

public static class SerGeometryOnlyBuilder
{
    private const string Status = "GEOMETRY_ONLY";
    private const string Profile = "COMPETITION_DISPLAY_V0";
    private const string ClaimLimit = "NON_FLIGHT_COMPETITION_DISPLAY";
    private const double BodyX = 0.3405;
    private const double BodyY = 0.2263;
    private const double BodyZ = 0.2263;
    private const double TaskFaceX = 0.17025;
    private const double MountX = 0.18525;
    private const double FlangeY = 0.160;
    private const double FlangeZ = 0.160;
    private const double FlangeDepth = 0.015;
    private const double AdapterPlateDepth = 0.012;
    private const double AdapterBossRadius = 0.050;
    private const double AdapterBossDepth = 0.015;

    private static ISldWorks sw;
    private static string partTemplate;
    private static string assemblyTemplate;
    private static readonly List<string> generatedFiles = new List<string>();
    private static readonly List<string> diagnostics = new List<string>();

    public static string Run(string projectRoot, string solidWorksRoot)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentUICulture = CultureInfo.InvariantCulture;

        string cadRoot = Path.Combine(
            projectRoot,
            "20_engineering",
            "cad",
            "Space_Embodied_Robot_CAD_V0_1");
        string evidenceDir = Path.Combine(cadRoot, "evidence");
        Directory.CreateDirectory(evidenceDir);

        partTemplate = Path.Combine(solidWorksRoot, "DocumentTemplates", "零件.PRTDOT");
        assemblyTemplate = Path.Combine(solidWorksRoot, "DocumentTemplates", "装配体.asmdot");
        RequireFile(partTemplate);
        RequireFile(assemblyTemplate);

        sw = (ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application"));
        sw.Visible = true;
        sw.CommandInProgress = true;
        sw.CloseAllDocuments(true);

        bool oldInputDim = sw.GetUserPreferenceToggle(10);
        sw.SetUserPreferenceToggle(10, false);

        try
        {
            string skeletonPath = Path.Combine(
                cadRoot, "00_Master_Skeleton", "SER_Master_Skeleton.SLDPRT");
            string busPath = Path.Combine(
                cadRoot, "01_Service_Bus", "01_Service_Bus.SLDPRT");
            string adapterPath = Path.Combine(
                cadRoot, "02_Robot_Mount", "02_B601_Mount_Adapter.SLDPRT");
            string b601AssemblyPath = Path.Combine(
                cadRoot, "03_B601_Interface", "B601_Reference_Assembly.SLDASM");
            string topAssemblyPath = Path.Combine(
                cadRoot, "Assembly", "12U_Master_Skeleton.SLDASM");

            CreateMasterSkeleton(skeletonPath);
            CreateServiceBus(busPath);
            CreateAdapter(adapterPath);

            string urdfPath = Path.Combine(
                projectRoot,
                "20_engineering",
                "cad",
                "spacecraft_layout",
                "arm_b601_v1",
                "arm_b601_v1.urdf");
            string meshDir = Path.Combine(
                projectRoot,
                "20_engineering",
                "cad",
                "spacecraft_layout",
                "arm_b601_v1",
                "meshes_b601_gripper");
            RequireFile(urdfPath);
            CreateB601ReferenceAssembly(
                urdfPath,
                meshDir,
                Path.Combine(cadRoot, "03_B601_Interface", "links"),
                b601AssemblyPath);

            string interferenceSummary = CreateTopAssembly(
                skeletonPath,
                busPath,
                adapterPath,
                b601AssemblyPath,
                topAssemblyPath,
                evidenceDir);

            sw.CommandInProgress = false;

            var output = new StringBuilder();
            output.AppendLine("RESULT|A3_GEOMETRY_ONLY_NATIVE_CAD_CREATED");
            output.AppendLine("SOLIDWORKS_VERSION|" + sw.RevisionNumber());
            output.AppendLine("PROFILE|" + Profile);
            output.AppendLine("STATUS|" + Status);
            output.AppendLine("NO_DYNAMICS_USE|TRUE");
            output.AppendLine("TARGET_EXCLUDED|TRUE");
            foreach (string path in generatedFiles)
            {
                var fi = new FileInfo(path);
                output.AppendLine(
                    "FILE|" + path + "|" + fi.Length.ToString(CultureInfo.InvariantCulture));
            }
            foreach (string item in diagnostics)
            {
                output.AppendLine("CHECK|" + item);
            }
            output.Append(interferenceSummary);
            return output.ToString();
        }
        finally
        {
            sw.SetUserPreferenceToggle(10, oldInputDim);
            sw.CommandInProgress = false;
        }
    }

    private static void CreateMasterSkeleton(string path)
    {
        IModelDoc2 doc = NewPart();
        AddCommonProperties(doc, "MASTER_SKELETON", "REFERENCE_GEOMETRY_ONLY");
        AddTextProperty(doc, "BODY_X_MM", "340.5");
        AddTextProperty(doc, "BODY_Y_MM", "226.3");
        AddTextProperty(doc, "BODY_Z_MM", "226.3");
        AddTextProperty(doc, "TASK_FACE_X_MM", "170.25");
        AddTextProperty(doc, "MOUNT_ORIGIN_X_MM", "185.25");
        AddTextProperty(doc, "MOUNT_RY_DEG", "90");
        AddTextProperty(doc, "T_SB", "UNKNOWN_DISABLED");
        AddTextProperty(doc, "T_E_TCP", "UNKNOWN_DISABLED");
        AddTextProperty(doc, "SENSOR_PACKAGE", "PROPOSED_NOT_MODELED");
        AddTextProperty(doc, "TARGET_BRANCH", "EXCLUDED");

        IFeature csS = doc.FeatureManager.CreateCoordinateSystemUsingNumericalValues(
            true, 0, 0, 0, true, 0, 0, 0);
        RequireFeature(csS, "CS_S");
        csS.Name = "CS_S";

        IFeature csM = doc.FeatureManager.CreateCoordinateSystemUsingNumericalValues(
            true, MountX, 0, 0, true, 0, Math.PI / 2.0, 0);
        RequireFeature(csM, "CS_M");
        csM.Name = "CS_M";

        IFeature csA0 = doc.FeatureManager.CreateCoordinateSystemUsingNumericalValues(
            true, MountX, 0, 0, true, 0, Math.PI / 2.0, 0);
        RequireFeature(csA0, "CS_A0");
        csA0.Name = "CS_A0";

        doc.SketchManager.Insert3DSketch(true);
        double hx = BodyX / 2.0;
        double hy = BodyY / 2.0;
        double hz = BodyZ / 2.0;
        AddBoxWire(doc, -hx, hx, -hy, hy, -hz, hz);
        doc.SketchManager.CreateLine(TaskFaceX, -hy, -hz, TaskFaceX, hy, -hz);
        doc.SketchManager.CreateLine(TaskFaceX, hy, -hz, TaskFaceX, hy, hz);
        doc.SketchManager.CreateLine(TaskFaceX, hy, hz, TaskFaceX, -hy, hz);
        doc.SketchManager.CreateLine(TaskFaceX, -hy, hz, TaskFaceX, -hy, -hz);
        doc.SketchManager.CreateLine(MountX, 0, 0, MountX + 0.100, 0, 0);
        doc.SketchManager.CreateLine(TaskFaceX, 0, 0.080, MountX, 0, 0.080);
        doc.SketchManager.Insert3DSketch(true);
        RenameLatestProfile(doc, "MASTER_ENVELOPE_AND_FRAME_WIRES");

        SaveDocument(doc, path);
        diagnostics.Add("MASTER_SKELETON|S_M_A0_CREATED|B_AND_TCP_DISABLED");
    }

    private static void CreateServiceBus(string path)
    {
        IModelDoc2 doc = NewPart();
        AddCommonProperties(doc, "SERVICE_BUS", "PARAMETRIC_NATIVE_SOLID");
        AddTextProperty(doc, "STACKUP_DECISION", "EMBEDDED_ADAPTER_V0_1");
        AddTextProperty(doc, "RAIL_COMPLIANCE", "NOT_CLAIMED_DISPLAY_PROFILE");

        CreateCenteredBox(
            doc,
            "Right",
            0,
            0,
            0,
            BodyY,
            BodyZ,
            BodyX / 2.0,
            "BUS_ENVELOPE_SKETCH",
            "BUS_WIDTH",
            "BUS_HEIGHT",
            "BUS_ENVELOPE",
            "BUS_HALF_LENGTH_POS",
            "BUS_HALF_LENGTH_NEG");

        IFeature taskPlane = CreateOffsetPlane(doc, "Right", TaskFaceX, "PLANE_TASK_FACE");

        SelectPlane(doc, taskPlane.Name);
        doc.SketchManager.InsertSketch(true);
        object[] recessSegments = (object[])doc.SketchManager.CreateCenterRectangle(
            0, 0, 0, FlangeY / 2.0, FlangeZ / 2.0, 0);
        NameLineDimension(doc, (ISketchSegment)recessSegments[0], "ADAPTER_RECESS_Y", FlangeY);
        NameLineDimension(doc, (ISketchSegment)recessSegments[1], "ADAPTER_RECESS_Z", FlangeZ);
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, "ADAPTER_RECESS_160_SKETCH");
        IFeature recess = doc.FeatureManager.FeatureCut3(
            true, false, false,
            0, 0,
            AdapterPlateDepth, 0,
            false, false, false, false,
            0, 0,
            false, false, false, false,
            false,
            true, true,
            false, false, false,
            0, 0, false);
        RequireFeature(recess, "ADAPTER_RECESS_160");
        recess.Name = "ADAPTER_RECESS_160";
        RenameDimension(doc, "D1@ADAPTER_RECESS_160", "ADAPTER_RECESS_DEPTH", AdapterPlateDepth);

        SelectPlane(doc, taskPlane.Name);
        doc.SketchManager.InsertSketch(true);
        object[] flangeSegments = (object[])doc.SketchManager.CreateCenterRectangle(
            0, 0, 0, FlangeY / 2.0, FlangeZ / 2.0, 0);
        NameLineDimension(doc, (ISketchSegment)flangeSegments[0], "SERVICER_FLANGE_Y", FlangeY);
        NameLineDimension(doc, (ISketchSegment)flangeSegments[1], "SERVICER_FLANGE_Z", FlangeZ);
        ISketchSegment innerCircle = doc.SketchManager.CreateCircleByRadius(
            0, 0, 0, AdapterBossRadius);
        NameCircleDimension(doc, innerCircle, "FLANGE_CENTER_CLEARANCE_DIAMETER");
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, "SERVICER_FLANGE_RING_SKETCH");
        IFeature flange = doc.FeatureManager.FeatureExtrusion3(
            true, false, false,
            0, 0,
            FlangeDepth, 0,
            false, false, false, false,
            0, 0,
            false, false, false, false,
            true, true, true,
            0, 0, false);
        RequireFeature(flange, "SERVICER_FLANGE_RING_160");
        flange.Name = "SERVICER_FLANGE_RING_160";
        RenameDimension(doc, "D1@SERVICER_FLANGE_RING_160", "SERVICER_FLANGE_DEPTH", FlangeDepth);

        IFeature csS = doc.FeatureManager.CreateCoordinateSystemUsingNumericalValues(
            true, 0, 0, 0, true, 0, 0, 0);
        RequireFeature(csS, "CS_S");
        csS.Name = "CS_S";

        IFeature csM = doc.FeatureManager.CreateCoordinateSystemUsingNumericalValues(
            true, MountX, 0, 0, true, 0, Math.PI / 2.0, 0);
        RequireFeature(csM, "CS_M");
        csM.Name = "CS_M";

        doc.EditRebuild3();
        SaveDocument(doc, path);
        double[] box = (double[])((IPartDoc)doc).GetPartBox(true);
        diagnostics.Add("SERVICE_BUS_BBOX|" + FormatArray(box));
    }

    private static void CreateAdapter(string path)
    {
        IModelDoc2 doc = NewPart();
        AddCommonProperties(doc, "ROBOT_MOUNT_ADAPTER", "PARAMETRIC_NATIVE_SOLID");
        AddTextProperty(doc, "M_FRAME_ORIGIN", "B601_MOUNT_FACE");
        AddTextProperty(doc, "A0_RELATION", "T_MA0_IDENTITY_GEOMETRY_ONLY");
        AddTextProperty(doc, "STACK_DIRECTION", "NEGATIVE_Z_M_INTO_SERVICER");
        AddTextProperty(doc, "BOLT_PATTERN_STATUS", "PCD80_REFERENCE_ONLY_NO_HOLE_DIAMETER");
        AddTextProperty(doc, "CABLE_PASSAGE_STATUS", "REFERENCE_KEEP_OUT_NOT_CUT");

        SelectPlane(doc, "Front");
        doc.SketchManager.InsertSketch(true);
        ISketchSegment bossCircle = doc.SketchManager.CreateCircleByRadius(
            0, 0, 0, AdapterBossRadius);
        NameCircleDimension(doc, bossCircle, "ADAPTER_BOSS_DIAMETER");
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, "ADAPTER_BOSS_SKETCH");
        IFeature boss = doc.FeatureManager.FeatureExtrusion3(
            true, false, true,
            0, 0,
            AdapterBossDepth, 0,
            false, false, false, false,
            0, 0,
            false, false, false, false,
            true, true, true,
            0, 0, false);
        RequireFeature(boss, "ADAPTER_BOSS");
        boss.Name = "ADAPTER_BOSS_D100";
        RenameDimension(doc, "D1@ADAPTER_BOSS_D100", "ADAPTER_BOSS_HEIGHT", AdapterBossDepth);

        IFeature platePlane = CreateOffsetPlane(
            doc, "Front", -AdapterBossDepth, "PLANE_ADAPTER_PLATE_FRONT");
        SelectPlane(doc, platePlane.Name);
        doc.SketchManager.InsertSketch(true);
        object[] plateSegments = (object[])doc.SketchManager.CreateCenterRectangle(
            0, 0, 0, FlangeY / 2.0, FlangeZ / 2.0, 0);
        NameLineDimension(doc, (ISketchSegment)plateSegments[0], "ADAPTER_PLATE_X", FlangeY);
        NameLineDimension(doc, (ISketchSegment)plateSegments[1], "ADAPTER_PLATE_Y", FlangeZ);
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, "ADAPTER_PLATE_SKETCH");
        IFeature plate = doc.FeatureManager.FeatureExtrusion3(
            true, false, true,
            0, 0,
            AdapterPlateDepth, 0,
            false, false, false, false,
            0, 0,
            false, false, false, false,
            true, true, true,
            0, 0, false);
        RequireFeature(plate, "ADAPTER_PLATE");
        plate.Name = "ADAPTER_PLATE_160";
        RenameDimension(doc, "D1@ADAPTER_PLATE_160", "ADAPTER_PLATE_THICKNESS", AdapterPlateDepth);

        SelectPlane(doc, "Front");
        doc.SketchManager.InsertSketch(true);
        double p = 0.02828;
        doc.SketchManager.CreatePoint(p, p, 0);
        doc.SketchManager.CreatePoint(-p, p, 0);
        doc.SketchManager.CreatePoint(-p, -p, 0);
        doc.SketchManager.CreatePoint(p, -p, 0);
        ISketchSegment pcd = doc.SketchManager.CreateCircleByRadius(0, 0, 0, 0.040);
        pcd.ConstructionGeometry = true;
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, "B601_BOLT_PATTERN_PCD80_PLACEHOLDER");

        SelectPlane(doc, platePlane.Name);
        doc.SketchManager.InsertSketch(true);
        object[] cableSegments = (object[])doc.SketchManager.CreateCenterRectangle(
            0.055, 0, 0, 0.065, 0.020, 0);
        foreach (object item in cableSegments)
        {
            ((ISketchSegment)item).ConstructionGeometry = true;
        }
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, "CABLE_PASSAGE_KEEP_OUT_20x40");

        IFeature cs = doc.FeatureManager.CreateCoordinateSystemUsingNumericalValues(
            true, 0, 0, 0, true, 0, 0, 0);
        RequireFeature(cs, "CS_M_A0");
        cs.Name = "CS_M_A0";

        doc.EditRebuild3();
        SaveDocument(doc, path);
        double[] box = (double[])((IPartDoc)doc).GetPartBox(true);
        diagnostics.Add("ADAPTER_BBOX_M|" + FormatArray(box));
    }

    private static void CreateB601ReferenceAssembly(
        string urdfPath,
        string meshDir,
        string linksDir,
        string assemblyPath)
    {
        Directory.CreateDirectory(linksDir);
        Dictionary<string, Transform3> transforms = ParseUrdfTransforms(urdfPath);
        string[] linkNames = new[]
        {
            "base_link", "link1", "link2", "link3", "link4",
            "link5", "link6", "gripper_link", "gripper_left", "gripper_right"
        };

        var partPaths = new Dictionary<string, string>();
        foreach (string link in linkNames)
        {
            string stlPath = Path.Combine(meshDir, link + ".STL");
            RequireFile(stlPath);
            StlBounds bounds = ReadBinaryStlBounds(stlPath);
            string partPath = Path.Combine(linksDir, link + "_bbox_ref.SLDPRT");
            CreateB601BoundingBoxPart(link, stlPath, bounds, partPath);
            partPaths[link] = partPath;
        }

        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddCommonProperties(doc, "B601_REFERENCE_ASSEMBLY", "URDF_MESH_BOUNDING_BOX_REFERENCE");
        AddTextProperty(doc, "TOPOLOGY", "10_LINKS_9_JOINTS");
        AddTextProperty(doc, "REFERENCE_POSE", "Q_ZERO_GEOMETRY_ONLY");
        AddTextProperty(doc, "SOURCE_URDF", urdfPath);
        AddTextProperty(doc, "VENDOR_STEP_IMPORTED", "FALSE");
        AddTextProperty(doc, "MESH_EXACT_GEOMETRY", "FALSE_BOUNDING_BOX_PROXY");
        AddTextProperty(doc, "PHYSICAL_TCP", "UNKNOWN_DISABLED");

        foreach (string link in linkNames)
        {
            Transform3 t = transforms[link];
            IComponent2 component = assembly.AddComponent5(
                partPaths[link], 0, "", false, "", t.T[0], t.T[1], t.T[2]);
            if (component == null)
            {
                throw new InvalidOperationException("Cannot add B601 component: " + link);
            }
            component.Transform2 = CreateMathTransform(t);
            FixAssemblyComponent(assembly, component);
        }

        doc.EditRebuild3();
        SaveDocument(doc, assemblyPath);
        diagnostics.Add(
            "B601_REFERENCE_COMPONENTS|" +
            assembly.GetComponentCount(true).ToString(CultureInfo.InvariantCulture));
    }

    private static void CreateB601BoundingBoxPart(
        string link,
        string sourceStl,
        StlBounds bounds,
        string path)
    {
        IModelDoc2 doc = NewPart();
        AddCommonProperties(doc, "B601_LINK_REFERENCE_" + link, "MESH_BOUNDING_BOX_PROXY");
        AddTextProperty(doc, "LINK_ID", link);
        AddTextProperty(doc, "SOURCE_STL", sourceStl);
        AddTextProperty(doc, "SOURCE_STL_SHA256", Sha256(sourceStl));
        AddTextProperty(doc, "SOURCE_TRIANGLES", bounds.Triangles.ToString(CultureInfo.InvariantCulture));
        AddTextProperty(doc, "BBOX_MIN_M", FormatArray(bounds.Min));
        AddTextProperty(doc, "BBOX_MAX_M", FormatArray(bounds.Max));
        AddTextProperty(doc, "PROXY_LIMIT", "CONSERVATIVE_ENVELOPE_NOT_EXACT_VENDOR_GEOMETRY");

        double centerX = 0.5 * (bounds.Min[0] + bounds.Max[0]);
        double centerY = 0.5 * (bounds.Min[1] + bounds.Max[1]);
        double centerZ = 0.5 * (bounds.Min[2] + bounds.Max[2]);
        double sizeX = bounds.Max[0] - bounds.Min[0];
        double sizeY = bounds.Max[1] - bounds.Min[1];
        double sizeZ = bounds.Max[2] - bounds.Min[2];

        string plane = "Right";
        if (Math.Abs(centerX) > 1e-9)
        {
            plane = CreateOffsetPlane(
                doc, "Right", centerX, "PLANE_BBOX_CENTER_X").Name;
        }
        CreateCenteredBox(
            doc,
            plane,
            // On the SOLIDWORKS Right plane, sketch U maps to -Z and V to +Y.
            // Negate the STL Z center so the native part box preserves XYZ.
            -centerZ,
            centerY,
            0,
            sizeZ,
            sizeY,
            sizeX / 2.0,
            "BBOX_SKETCH_" + link,
            "BBOX_Z",
            "BBOX_Y",
            "BBOX_PROXY_" + link,
            "BBOX_HALF_X_POS",
            "BBOX_HALF_X_NEG");

        SaveDocument(doc, path);
    }

    private static string CreateTopAssembly(
        string skeletonPath,
        string busPath,
        string adapterPath,
        string b601AssemblyPath,
        string assemblyPath,
        string evidenceDir)
    {
        IModelDoc2 doc = NewAssembly();
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        AddCommonProperties(doc, "SPACE_EMBODIED_ROBOT_DIGITAL_HOST", "NATIVE_TOP_ASSEMBLY");
        AddTextProperty(doc, "ASSEMBLY_ID", "12U_MASTER_SKELETON_V0_1");
        AddTextProperty(doc, "T_SM_MM_RY_DEG", "[185.25,0,0];RY(+90)");
        AddTextProperty(doc, "T_SB", "UNKNOWN_DISABLED");
        AddTextProperty(doc, "PHYSICAL_TCP", "UNKNOWN_DISABLED");
        AddTextProperty(doc, "SENSOR_PACKAGE", "PROPOSED_NOT_MODELED");
        AddTextProperty(doc, "TARGET_INTERFACE", "EXCLUDED");
        AddTextProperty(doc, "MASS_PROPERTIES_USE", "PROHIBITED");

        IComponent2 skeleton = AddAssemblyComponent(assembly, skeletonPath, Transform3.Identity());
        skeleton.Visible = 0;
        AddAssemblyComponent(assembly, busPath, Transform3.Identity());

        Transform3 tSm = new Transform3(
            new double[,]
            {
                { 0, 0, 1 },
                { 0, 1, 0 },
                { -1, 0, 0 }
            },
            new[] { MountX, 0.0, 0.0 });
        AddAssemblyComponent(assembly, adapterPath, tSm);
        AddAssemblyComponent(assembly, b601AssemblyPath, tSm);

        doc.EditRebuild3();
        SaveDocument(doc, assemblyPath);

        doc.ShowNamedView2("", 7);
        doc.ViewZoomtofit2();
        string bmpPath = Path.Combine(evidenceDir, "12U_B601_geometry_only_isometric.bmp");
        bool bmpOk = doc.SaveBMP(bmpPath, 1600, 900);
        if (bmpOk)
        {
            generatedFiles.Add(bmpPath);
        }
        diagnostics.Add("TOP_ASSEMBLY_COMPONENTS|" +
            assembly.GetComponentCount(true).ToString(CultureInfo.InvariantCulture));
        diagnostics.Add("TOP_ASSEMBLY_BBOX_S|" + FormatArray((double[])assembly.GetBox(0)));
        diagnostics.Add("BMP_EXPORT|" + (bmpOk ? "PASS" : "FAIL"));

        var report = new StringBuilder();
        InterferenceDetectionMgr manager = assembly.InterferenceDetectionManager;
        manager.TreatCoincidenceAsInterference = false;
        manager.TreatSubAssembliesAsComponents = true;
        manager.IgnoreHiddenBodies = true;
        object interferenceObjects = manager.GetInterferences();
        int count = manager.GetInterferenceCount();
        report.AppendLine("INTERFERENCE_COUNT|" + count.ToString(CultureInfo.InvariantCulture));

        if (interferenceObjects is object[])
        {
            object[] items = (object[])interferenceObjects;
            for (int i = 0; i < items.Length; i++)
            {
                Interference interference = (Interference)items[i];
                var names = new List<string>();
                object compsObj = interference.Components;
                if (compsObj is object[])
                {
                    foreach (object compObj in (object[])compsObj)
                    {
                        names.Add(((IComponent2)compObj).Name2);
                    }
                }
                report.AppendLine(
                    "INTERFERENCE|" +
                    string.Join("+", names.ToArray()) + "|" +
                    interference.Volume.ToString("R", CultureInfo.InvariantCulture) + "|" +
                    (interference.IsPossibleInterference ? "POSSIBLE" : "EXACT"));
            }
        }
        manager.Done();
        SaveDocument(doc, assemblyPath);
        return report.ToString();
    }

    private static IComponent2 AddAssemblyComponent(
        IAssemblyDoc assembly,
        string path,
        Transform3 transform)
    {
        IComponent2 component = assembly.AddComponent5(
            path, 0, "", false, "", transform.T[0], transform.T[1], transform.T[2]);
        if (component == null)
        {
            throw new InvalidOperationException("Cannot add component: " + path);
        }
        component.Transform2 = CreateMathTransform(transform);
        FixAssemblyComponent(assembly, component);
        return component;
    }

    private static void FixAssemblyComponent(
        IAssemblyDoc assembly,
        IComponent2 component)
    {
        component.Select4(false, null, false);
        assembly.FixComponent();
        component.DeSelect();
    }

    private static MathTransform CreateMathTransform(Transform3 transform)
    {
        IMathUtility utility = (IMathUtility)sw.GetMathUtility();
        double[] data = new double[16];
        // The research frame contract uses column-vector transforms, whereas
        // SOLIDWORKS component transforms apply the 3x3 block to row vectors.
        // Store the transpose so both representations express the same pose.
        data[0] = transform.R[0, 0];
        data[1] = transform.R[1, 0];
        data[2] = transform.R[2, 0];
        data[3] = transform.R[0, 1];
        data[4] = transform.R[1, 1];
        data[5] = transform.R[2, 1];
        data[6] = transform.R[0, 2];
        data[7] = transform.R[1, 2];
        data[8] = transform.R[2, 2];
        data[9] = transform.T[0];
        data[10] = transform.T[1];
        data[11] = transform.T[2];
        data[12] = 1.0;
        data[13] = 0.0;
        data[14] = 0.0;
        data[15] = 0.0;
        return (MathTransform)utility.CreateTransform(data);
    }

    private static Dictionary<string, Transform3> ParseUrdfTransforms(string urdfPath)
    {
        var doc = new XmlDocument();
        doc.Load(urdfPath);
        var transforms = new Dictionary<string, Transform3>();
        transforms["base_link"] = Transform3.Identity();

        foreach (XmlNode joint in doc.SelectNodes("/robot/joint"))
        {
            string parent = joint.SelectSingleNode("parent").Attributes["link"].Value;
            string child = joint.SelectSingleNode("child").Attributes["link"].Value;
            XmlNode origin = joint.SelectSingleNode("origin");
            double[] xyz = ParseTriple(origin.Attributes["xyz"].Value);
            double[] rpy = ParseTriple(origin.Attributes["rpy"].Value);
            Transform3 local = Transform3.FromXyzRpy(xyz, rpy);
            if (!transforms.ContainsKey(parent))
            {
                throw new InvalidOperationException("URDF parent transform not resolved: " + parent);
            }
            transforms[child] = Transform3.Multiply(transforms[parent], local);
        }
        return transforms;
    }

    private static double[] ParseTriple(string text)
    {
        string[] parts = text.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
        return parts.Select(x => double.Parse(x, CultureInfo.InvariantCulture)).ToArray();
    }

    private static StlBounds ReadBinaryStlBounds(string path)
    {
        using (var stream = File.OpenRead(path))
        using (var reader = new BinaryReader(stream))
        {
            reader.ReadBytes(80);
            uint triangles = reader.ReadUInt32();
            double[] min = { double.PositiveInfinity, double.PositiveInfinity, double.PositiveInfinity };
            double[] max = { double.NegativeInfinity, double.NegativeInfinity, double.NegativeInfinity };
            for (uint i = 0; i < triangles; i++)
            {
                reader.ReadSingle();
                reader.ReadSingle();
                reader.ReadSingle();
                for (int vertex = 0; vertex < 3; vertex++)
                {
                    for (int axis = 0; axis < 3; axis++)
                    {
                        double value = reader.ReadSingle();
                        if (value < min[axis]) min[axis] = value;
                        if (value > max[axis]) max[axis] = value;
                    }
                }
                reader.ReadUInt16();
            }
            return new StlBounds(triangles, min, max);
        }
    }

    private static void CreateCenteredBox(
        IModelDoc2 doc,
        string plane,
        double centerU,
        double centerV,
        double centerW,
        double sizeU,
        double sizeV,
        double halfDepth,
        string sketchName,
        string dimUName,
        string dimVName,
        string featureName,
        string depthPosName,
        string depthNegName)
    {
        SelectPlane(doc, plane);
        doc.SketchManager.InsertSketch(true);
        ISketchSegment[] segments = new ISketchSegment[4];
        doc.SketchManager.AddToDB = true;
        try
        {
            double u0 = centerU - sizeU / 2.0;
            double u1 = centerU + sizeU / 2.0;
            double v0 = centerV - sizeV / 2.0;
            double v1 = centerV + sizeV / 2.0;
            segments[0] = doc.SketchManager.CreateLine(
                u0, v0, centerW, u1, v0, centerW);
            segments[1] = doc.SketchManager.CreateLine(
                u1, v0, centerW, u1, v1, centerW);
            segments[2] = doc.SketchManager.CreateLine(
                u1, v1, centerW, u0, v1, centerW);
            segments[3] = doc.SketchManager.CreateLine(
                u0, v1, centerW, u0, v0, centerW);
        }
        finally
        {
            doc.SketchManager.AddToDB = false;
        }
        NameLineDimension(doc, segments[0], dimUName, sizeU);
        NameLineDimension(doc, segments[1], dimVName, sizeV);
        doc.SketchManager.InsertSketch(true);
        RenameLatestProfile(doc, sketchName);

        IFeature feature = doc.FeatureManager.FeatureExtrusion3(
            false, false, false,
            0, 0,
            halfDepth, halfDepth,
            false, false, false, false,
            0, 0,
            false, false, false, false,
            true, true, true,
            0, 0, false);
        RequireFeature(feature, featureName);
        feature.Name = featureName;
        RenameDimension(doc, "D1@" + featureName, depthPosName, halfDepth);
        RenameDimension(doc, "D2@" + featureName, depthNegName, halfDepth);
    }

    private static IFeature CreateOffsetPlane(
        IModelDoc2 doc,
        string basePlane,
        double offset,
        string name)
    {
        SelectPlane(doc, basePlane);
        int constraint = 8;
        double distance = offset;
        if (offset < 0)
        {
            constraint = 8 | 256;
            distance = -offset;
        }
        IFeature feature = (IFeature)doc.FeatureManager.InsertRefPlane(
            constraint, distance, 0, 0, 0, 0);
        RequireFeature(feature, name);
        feature.Name = name;
        doc.ClearSelection2(true);
        return feature;
    }

    private static void NameLineDimension(
        IModelDoc2 doc,
        ISketchSegment segment,
        string name,
        double value)
    {
        doc.ClearSelection2(true);
        segment.Select(false);
        IDisplayDimension display = (IDisplayDimension)doc.AddDimension2(0.2, 0.2, 0);
        if (display == null)
        {
            throw new InvalidOperationException("Cannot add dimension: " + name);
        }
        IDimension dimension = (IDimension)display.GetDimension();
        dimension.Name = name;
        dimension.SetSystemValue3(value, 1, null);
        doc.ClearSelection2(true);
    }

    private static void NameCircleDimension(
        IModelDoc2 doc,
        ISketchSegment circle,
        string name)
    {
        doc.ClearSelection2(true);
        circle.Select(false);
        IDisplayDimension display = (IDisplayDimension)doc.AddDimension2(0.1, 0.1, 0);
        if (display == null)
        {
            throw new InvalidOperationException("Cannot add circle dimension: " + name);
        }
        IDimension dimension = (IDimension)display.GetDimension();
        dimension.Name = name;
        doc.ClearSelection2(true);
    }

    private static void RenameDimension(
        IModelDoc2 doc,
        string selectionName,
        string name,
        double value)
    {
        IDimension dimension = (IDimension)doc.Parameter(selectionName);
        if (dimension == null)
        {
            throw new InvalidOperationException("Cannot find dimension: " + selectionName);
        }
        dimension.Name = name;
        dimension.SetSystemValue3(value, 1, null);
    }

    private static void RenameLatestProfile(IModelDoc2 doc, string name)
    {
        IFeature latest = null;
        for (IFeature feature = (IFeature)doc.FirstFeature();
             feature != null;
             feature = (IFeature)feature.GetNextFeature())
        {
            string type = feature.GetTypeName2();
            if (type != null && type.IndexOf("ProfileFeature", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                latest = feature;
            }
        }
        if (latest != null)
        {
            latest.Name = name;
        }
    }

    private static void AddBoxWire(
        IModelDoc2 doc,
        double xmin,
        double xmax,
        double ymin,
        double ymax,
        double zmin,
        double zmax)
    {
        double[][] p =
        {
            new[] { xmin, ymin, zmin }, new[] { xmin, ymax, zmin },
            new[] { xmin, ymax, zmax }, new[] { xmin, ymin, zmax },
            new[] { xmax, ymin, zmin }, new[] { xmax, ymax, zmin },
            new[] { xmax, ymax, zmax }, new[] { xmax, ymin, zmax }
        };
        int[,] edges =
        {
            { 0, 1 }, { 1, 2 }, { 2, 3 }, { 3, 0 },
            { 4, 5 }, { 5, 6 }, { 6, 7 }, { 7, 4 },
            { 0, 4 }, { 1, 5 }, { 2, 6 }, { 3, 7 }
        };
        for (int i = 0; i < edges.GetLength(0); i++)
        {
            double[] a = p[edges[i, 0]];
            double[] b = p[edges[i, 1]];
            doc.SketchManager.CreateLine(a[0], a[1], a[2], b[0], b[1], b[2]);
        }
    }

    private static IModelDoc2 NewPart()
    {
        IModelDoc2 doc = (IModelDoc2)sw.NewDocument(partTemplate, 0, 0, 0);
        if (doc == null) throw new InvalidOperationException("Cannot create part document");
        return doc;
    }

    private static IModelDoc2 NewAssembly()
    {
        IModelDoc2 doc = (IModelDoc2)sw.NewDocument(assemblyTemplate, 0, 0, 0);
        if (doc == null) throw new InvalidOperationException("Cannot create assembly document");
        return doc;
    }

    private static void SaveDocument(IModelDoc2 doc, string path)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        int errors = 0;
        int warnings = 0;
        bool saved = doc.Extension.SaveAs(path, 0, 1, null, ref errors, ref warnings);
        if (!saved || errors != 0)
        {
            throw new InvalidOperationException(
                "Save failed: " + path + " errors=" + errors + " warnings=" + warnings);
        }
        if (!generatedFiles.Contains(path, StringComparer.OrdinalIgnoreCase))
        {
            generatedFiles.Add(path);
        }
    }

    private static void AddCommonProperties(
        IModelDoc2 doc,
        string role,
        string representation)
    {
        AddTextProperty(doc, "STATUS", Status);
        AddTextProperty(doc, "PROFILE", Profile);
        AddTextProperty(doc, "CLAIM_LIMIT", ClaimLimit);
        AddTextProperty(doc, "NO_DYNAMICS_USE", "TRUE");
        AddTextProperty(doc, "TARGET_INCLUDED", "FALSE");
        AddTextProperty(doc, "ROLE", role);
        AddTextProperty(doc, "REPRESENTATION", representation);
        AddTextProperty(doc, "SOURCE_CONTRACT",
            "10_research/space_embodied_robotics/comp_prot_03_a3_g0_evidence_closure/solidworks_skeleton_input_v0_1.yaml");
        AddTextProperty(doc, "CREATED_ON", "2026-07-23");
    }

    private static void AddTextProperty(IModelDoc2 doc, string name, string value)
    {
        CustomPropertyManager manager = doc.Extension.CustomPropertyManager[""];
        manager.Add3(name, 30, value, 2);
    }

    private static void SelectPlane(IModelDoc2 doc, string name)
    {
        doc.ClearSelection2(true);
        bool selected = doc.Extension.SelectByID2(name, "PLANE", 0, 0, 0, false, 0, null, 0);
        if (!selected)
        {
            throw new InvalidOperationException("Cannot select plane: " + name);
        }
    }

    private static void RequireFeature(IFeature feature, string name)
    {
        if (feature == null)
        {
            throw new InvalidOperationException("Feature creation failed: " + name);
        }
    }

    private static void RequireFile(string path)
    {
        if (!File.Exists(path))
        {
            throw new FileNotFoundException("Required file missing", path);
        }
    }

    private static string Sha256(string path)
    {
        using (SHA256 sha = SHA256.Create())
        using (FileStream stream = File.OpenRead(path))
        {
            return BitConverter.ToString(sha.ComputeHash(stream))
                .Replace("-", "")
                .ToLowerInvariant();
        }
    }

    private static string FormatArray(double[] values)
    {
        return string.Join(",", values.Select(
            value => value.ToString("R", CultureInfo.InvariantCulture)).ToArray());
    }

    private sealed class StlBounds
    {
        public readonly uint Triangles;
        public readonly double[] Min;
        public readonly double[] Max;

        public StlBounds(uint triangles, double[] min, double[] max)
        {
            Triangles = triangles;
            Min = min;
            Max = max;
        }
    }

    private sealed class Transform3
    {
        public readonly double[,] R;
        public readonly double[] T;

        public Transform3(double[,] rotation, double[] translation)
        {
            R = rotation;
            T = translation;
        }

        public static Transform3 Identity()
        {
            return new Transform3(
                new double[,]
                {
                    { 1, 0, 0 },
                    { 0, 1, 0 },
                    { 0, 0, 1 }
                },
                new[] { 0.0, 0.0, 0.0 });
        }

        public static Transform3 FromXyzRpy(double[] xyz, double[] rpy)
        {
            double cr = Math.Cos(rpy[0]);
            double sr = Math.Sin(rpy[0]);
            double cp = Math.Cos(rpy[1]);
            double sp = Math.Sin(rpy[1]);
            double cy = Math.Cos(rpy[2]);
            double sy = Math.Sin(rpy[2]);
            double[,] rotation =
            {
                { cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr },
                { sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr },
                { -sp, cp * sr, cp * cr }
            };
            return new Transform3(rotation, xyz);
        }

        public static Transform3 Multiply(Transform3 a, Transform3 b)
        {
            var rotation = new double[3, 3];
            var translation = new double[3];
            for (int i = 0; i < 3; i++)
            {
                for (int j = 0; j < 3; j++)
                {
                    for (int k = 0; k < 3; k++)
                    {
                        rotation[i, j] += a.R[i, k] * b.R[k, j];
                    }
                }
                translation[i] = a.T[i];
                for (int k = 0; k < 3; k++)
                {
                    translation[i] += a.R[i, k] * b.T[k];
                }
            }
            return new Transform3(rotation, translation);
        }
    }
}
