using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Xml;
using SolidWorks.Interop.sldworks;

public static class SerEngineeringVisualV1Inspector
{
    private static ISldWorks sw;
    private static readonly List<CheckResult> checks = new List<CheckResult>();
    private static readonly StringBuilder log = new StringBuilder();

    public static string Run(string projectRoot)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentUICulture = CultureInfo.InvariantCulture;
        checks.Clear();
        log.Clear();

        string cadRoot = Path.Combine(
            projectRoot, "20_engineering", "cad",
            "Space_Embodied_Robot_CAD_V1_0");
        string evidenceDir = Path.Combine(cadRoot, "evidence");
        string manifestPath = Path.Combine(
            evidenceDir, "native_component_manifest.csv");
        RequireFile(manifestPath);

        sw = (ISldWorks)Activator.CreateInstance(
            Type.GetTypeFromProgID("SldWorks.Application"));
        sw.Visible = true;
        sw.CommandInProgress = true;

        log.AppendLine("INSPECTOR|SER_ENGINEERING_VISUAL_V1_0");
        log.AppendLine("SOLIDWORKS_VERSION|" + sw.RevisionNumber());
        log.AppendLine("MODE|READ_ONLY_REOPEN_AND_REBUILD");

        try
        {
            List<ManifestRecord> records = ReadManifest(manifestPath, cadRoot);
            Check("NATIVE_MANIFEST_PRESENT", records.Count > 0,
                "records=" + records.Count);
            Check("NATIVE_HASHES_MATCH",
                records.All(x => File.Exists(x.Path) &&
                                 Sha256(x.Path) == x.Sha256),
                "manifest records=" + records.Count);

            foreach (ManifestRecord record in records)
            {
                InspectDocument(record);
            }

            string topPath = Path.Combine(
                cadRoot, "Assembly", "Space_Embodied_Robot_V1_0.SLDASM");
            string armPath = Path.Combine(
                cadRoot, "03_B601_Visual", "B601_Visual_Assembly.SLDASM");
            string urdfPath = Path.Combine(
                projectRoot, "20_engineering", "cad", "spacecraft_layout",
                "arm_b601_v1", "arm_b601_v1.urdf");
            string sensorPath = Path.Combine(
                cadRoot, "05_Sensor_Reference",
                "Sensor_Semantic_Reference.SLDPRT");
            string endPath = Path.Combine(
                cadRoot, "06_End_Effector_Reference",
                "E_Virtual_Reference.SLDPRT");
            string targetPartPath = Path.Combine(
                cadRoot, "08_Target_Scene_Reference",
                "Target_Scene_Reference_Visual.SLDPRT");
            string targetScenePath = Path.Combine(
                cadRoot, "08_Target_Scene_Reference",
                "Target_Scene_Reference.SLDASM");

            InspectTopAssembly(topPath);
            InspectArmAssembly(armPath, urdfPath);
            InspectSensor(sensorPath);
            InspectEndReference(endPath);
            InspectTarget(targetPartPath, targetScenePath);
            InspectViews(evidenceDir);

            Check("NO_STEP_IN_V1_TREE",
                !Directory.EnumerateFiles(cadRoot, "*", SearchOption.AllDirectories)
                    .Any(x => x.EndsWith(".step", StringComparison.OrdinalIgnoreCase) ||
                              x.EndsWith(".stp", StringComparison.OrdinalIgnoreCase)),
                "vendor STEP absent");

            bool overall = checks.All(x => x.Pass);
            log.AppendLine("CHECK_TOTAL|" + checks.Count);
            log.AppendLine("CHECK_PASS|" + checks.Count(x => x.Pass));
            log.AppendLine("CHECK_FAIL|" + checks.Count(x => !x.Pass));
            log.AppendLine("OVERALL|" + (overall ? "PASS" : "FAIL"));

            Directory.CreateDirectory(evidenceDir);
            File.WriteAllText(
                Path.Combine(evidenceDir, "native_inspection.log"),
                log.ToString(), new UTF8Encoding(false));
            WriteJson(
                Path.Combine(evidenceDir, "native_inspection.json"),
                checks, overall);
            return log.ToString();
        }
        finally
        {
            sw.CommandInProgress = false;
        }
    }

    private static void InspectDocument(ManifestRecord record)
    {
        int type = record.Type == "ASSEMBLY" ? 2 : 1;
        IModelDoc2 doc = OpenReadOnly(record.Path, type);
        bool rebuilt = doc.ForceRebuild3(false);
        Check("OPEN_REBUILD:" + record.RelativePath, rebuilt,
            "open=PASS; rebuild=" + (rebuilt ? "PASS" : "FAIL"));

        string[] required =
        {
            "STATUS", "PROFILE", "DESIGN_CLASS", "OBJECT_ID", "PARENT_ID",
            "REPRESENTATION_LAYER", "EVIDENCE_STATE", "SOURCE_REFERENCE",
            "SOURCE_SHA256", "FRAME_ID", "SEMANTIC_ROLE", "MASS_OWNER",
            "MASS_CONTRIBUTION", "NO_DYNAMICS_USE", "CLAIM_LIMIT",
            "BLOCKED_CONSUMERS", "MANUFACTURING_AUTHORITY",
            "EXECUTION_AUTHORITY", "TARGET_INCLUDED", "VENDOR_STEP_USED",
            "CREATED_ON"
        };
        bool propertyPass = required.All(x => HasProperty(doc, x));
        Check("IDENTITY_PROPERTIES:" + record.RelativePath, propertyPass,
            "required=" + required.Length);
        Check("NO_SOURCE_REF_ALIAS:" + record.RelativePath,
            !HasProperty(doc, "SOURCE_REF"), "canonical=SOURCE_REFERENCE");
        Check("NO_DYNAMICS_USE:" + record.RelativePath,
            Property(doc, "NO_DYNAMICS_USE") == "TRUE",
            Property(doc, "NO_DYNAMICS_USE"));
        Check("MASS_CONTRIBUTION_FALSE:" + record.RelativePath,
            Property(doc, "MASS_CONTRIBUTION") ==
                "FALSE_CAD_VISUAL_ONLY",
            Property(doc, "MASS_CONTRIBUTION"));
        Check("VENDOR_STEP_FALSE:" + record.RelativePath,
            Property(doc, "VENDOR_STEP_USED") == "FALSE",
            Property(doc, "VENDOR_STEP_USED"));

        if (type == 2)
        {
            IAssemblyDoc assembly = (IAssemblyDoc)doc;
            object componentObject = assembly.GetComponents(true);
            IEnumerable<IComponent2> components =
                componentObject is object[]
                ? ((object[])componentObject).Cast<object>()
                    .Select(x => (IComponent2)x)
                : Enumerable.Empty<IComponent2>();
            bool referencesPass = components.All(
                x => !string.IsNullOrWhiteSpace(x.GetPathName()) &&
                     File.Exists(x.GetPathName()));
            Check("ASSEMBLY_REFERENCES:" + record.RelativePath,
                referencesPass,
                "components=" + components.Count());
        }

        sw.CloseDoc(doc.GetTitle());
    }

    private static void InspectTopAssembly(string path)
    {
        IModelDoc2 doc = OpenReadOnly(path, 2);
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        List<IComponent2> components = Components(assembly, true);
        List<string> paths = components.Select(x => x.GetPathName()).ToList();

        Check("TOP_COMPONENT_COUNT", components.Count == 8,
            "actual=" + components.Count);
        Check("TOP_TARGET_EXCLUDED",
            !paths.Any(x => x.IndexOf(
                "Target_Scene", StringComparison.OrdinalIgnoreCase) >= 0) &&
            Property(doc, "TARGET_IN_ACTIVE_ASSEMBLY") == "FALSE",
            "property=" + Property(doc, "TARGET_IN_ACTIVE_ASSEMBLY"));
        Check("TOP_T_SB_DISABLED",
            Property(doc, "T_SB") == "UNKNOWN_DISABLED",
            Property(doc, "T_SB"));
        Check("TOP_PHYSICAL_TCP_DISABLED",
            Property(doc, "PHYSICAL_TCP") == "UNKNOWN_DISABLED",
            Property(doc, "PHYSICAL_TCP"));
        Check("TOP_CAD_MASS_AUTHORITY_FALSE",
            Property(doc, "CAD_DERIVED_MASS_AUTHORITY") == "FALSE",
            Property(doc, "CAD_DERIVED_MASS_AUTHORITY"));

        double[] expectedTSm =
        {
            0, 0, -1,
            0, 1, 0,
            1, 0, 0,
            0.18525, 0, 0,
            1, 0, 0, 0
        };
        foreach (string token in new[]
        {
            "B601_Mount_Module_Visual", "B601_Visual_Assembly"
        })
        {
            IComponent2 component = components.FirstOrDefault(
                x => Path.GetFileNameWithoutExtension(x.GetPathName())
                    .Equals(token, StringComparison.OrdinalIgnoreCase));
            double[] transform = component == null || component.Transform2 == null
                ? null : (double[])component.Transform2.ArrayData;
            double error = MaxAbsDifference(transform, expectedTSm);
            Check("TOP_T_SM:" + token, error < 1e-10,
                "max_abs_error=" + error.ToString("R"));
        }

        InterferenceDetectionMgr manager =
            assembly.InterferenceDetectionManager;
        manager.TreatCoincidenceAsInterference = false;
        manager.TreatSubAssembliesAsComponents = true;
        manager.IgnoreHiddenBodies = true;
        manager.GetInterferences();
        int interferenceCount = manager.GetInterferenceCount();
        Check(
            "STATIC_INTERFERENCE_SCOPE_RECORDED",
            interferenceCount >= 0,
            "configuration=DEPLOYED_REFERENCE_Q0; count=" +
            interferenceCount + "; not_global_collision_safety");
        manager.Done();
        sw.CloseDoc(doc.GetTitle());
    }

    private static void InspectArmAssembly(string path, string urdfPath)
    {
        IModelDoc2 doc = OpenReadOnly(path, 2);
        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        List<IComponent2> components = Components(assembly, true);
        UrdfExpectation urdf = ParseUrdfExpectation(urdfPath);
        string[] links =
        {
            "base_link", "link1", "link2", "link3", "link4",
            "link5", "link6", "gripper_link", "gripper_left",
            "gripper_right"
        };
        List<string> componentFiles = components.Select(
            x => Path.GetFileNameWithoutExtension(x.GetPathName())).ToList();
        Check("B601_COMPONENT_COUNT", components.Count == 12,
            "actual=" + components.Count);
        Check("B601_TEN_LINKS",
            links.All(x => componentFiles.Contains(
                x + "_visual", StringComparer.OrdinalIgnoreCase)),
            "links=" + links.Count(x => componentFiles.Contains(
                x + "_visual", StringComparer.OrdinalIgnoreCase)));
        Check("B601_TOPOLOGY_PROPERTY",
            Property(doc, "TOPOLOGY") == "10_LINKS_9_JOINTS",
            Property(doc, "TOPOLOGY"));
        Check("B601_JOINT_TYPES",
            Property(doc, "JOINT_TYPES") == "6R|1_FIXED|2_PRISMATIC",
            Property(doc, "JOINT_TYPES"));
        Check("B601_REFERENCE_POSE_Q0",
            Property(doc, "REFERENCE_POSE") == "Q_ZERO",
            Property(doc, "REFERENCE_POSE"));
        Check("B601_NOT_VENDOR_EXACT",
            Property(doc, "NOT_VENDOR_EXACT_CAD") == "TRUE",
            Property(doc, "NOT_VENDOR_EXACT_CAD"));
        Check("B601_PHYSICAL_TCP_DISABLED",
            Property(doc, "PHYSICAL_TCP") == "UNKNOWN_DISABLED",
            Property(doc, "PHYSICAL_TCP"));
        Check("B601_URDF_SOURCE_HASH",
            Property(doc, "SOURCE_SHA256") == Sha256(urdfPath),
            "source=" + urdfPath);

        string linksDir = Path.Combine(Path.GetDirectoryName(path), "links");
        foreach (string link in links)
        {
            IComponent2 linkComponent = components.FirstOrDefault(
                x => Path.GetFileNameWithoutExtension(x.GetPathName())
                    .Equals(
                        link + "_visual",
                        StringComparison.OrdinalIgnoreCase));
            double[] actualTransform =
                linkComponent == null || linkComponent.Transform2 == null
                ? null : (double[])linkComponent.Transform2.ArrayData;
            double transformError = MaxAbsDifference(
                actualTransform, urdf.Transforms[link].ToSwArray());
            Check("B601_Q0_TRANSFORM:" + link,
                transformError < 1e-10,
                "max_abs_error=" + transformError.ToString("R"));

            string linkPath = Path.Combine(
                linksDir, link + "_visual.SLDPRT");
            IModelDoc2 linkDoc = OpenReadOnly(linkPath, 1);
            string expectedParent = urdf.ParentJoint.ContainsKey(link)
                ? urdf.ParentJoint[link] : "NONE_BASE_LINK";
            string expectedChildren = urdf.ChildJoints.ContainsKey(link)
                ? string.Join("|", urdf.ChildJoints[link].ToArray())
                : "NONE";
            string sourcePath = Property(linkDoc, "SOURCE_REFERENCE");
            bool sourceHashPass =
                File.Exists(sourcePath) &&
                Property(linkDoc, "SOURCE_SHA256") == Sha256(sourcePath);
            bool pass =
                Property(linkDoc, "REPRESENTATION_LAYER") == "VISUAL_SHELL" &&
                Property(linkDoc, "LINK_ID") == link &&
                Property(linkDoc, "PARENT_JOINT") == expectedParent &&
                Property(linkDoc, "CHILD_JOINT") == expectedChildren &&
                Property(linkDoc, "PHYSICAL_RESERVED_STATE") ==
                    "UNKNOWN_BLOCKED_NOT_MODELED" &&
                Property(linkDoc, "CAD_MATERIAL_AUTHORITY") == "FALSE" &&
                Property(linkDoc, "CONTACT_GEOMETRY_ACTIVE") == "FALSE" &&
                sourcePath.EndsWith(
                    ".STL", StringComparison.OrdinalIgnoreCase) &&
                sourceHashPass;
            Check("B601_THREE_LAYER:" + link, pass,
                "source=" + sourcePath +
                "; source_hash=" + (sourceHashPass ? "PASS" : "FAIL"));
            sw.CloseDoc(linkDoc.GetTitle());
        }
        sw.CloseDoc(doc.GetTitle());
    }

    private static UrdfExpectation ParseUrdfExpectation(string path)
    {
        RequireFile(path);
        XmlDocument xml = new XmlDocument();
        xml.Load(path);
        UrdfExpectation data = new UrdfExpectation();
        data.Transforms["base_link"] = MatrixTransform.Identity();
        foreach (XmlNode node in xml.SelectNodes("/robot/joint"))
        {
            string name = node.Attributes["name"].Value;
            string parent =
                node.SelectSingleNode("parent").Attributes["link"].Value;
            string child =
                node.SelectSingleNode("child").Attributes["link"].Value;
            XmlNode origin = node.SelectSingleNode("origin");
            double[] xyz = ParseTriple(origin.Attributes["xyz"].Value);
            double[] rpy = ParseTriple(origin.Attributes["rpy"].Value);
            if (!data.Transforms.ContainsKey(parent))
            {
                throw new InvalidOperationException(
                    "URDF parent transform unresolved: " + parent);
            }
            data.Transforms[child] = MatrixTransform.Multiply(
                data.Transforms[parent],
                MatrixTransform.FromXyzRpy(xyz, rpy));
            data.ParentJoint[child] = name;
            if (!data.ChildJoints.ContainsKey(parent))
            {
                data.ChildJoints[parent] = new List<string>();
            }
            data.ChildJoints[parent].Add(name);
        }
        if (data.Transforms.Count != 10)
        {
            throw new InvalidOperationException(
                "URDF expected 10 link transforms; actual=" +
                data.Transforms.Count);
        }
        return data;
    }

    private static double[] ParseTriple(string text)
    {
        return text.Split(
                new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries)
            .Select(x => double.Parse(x, CultureInfo.InvariantCulture))
            .ToArray();
    }

    private static void InspectSensor(string path)
    {
        IModelDoc2 doc = OpenReadOnly(path, 1);
        bool pass =
            Property(doc, "REPRESENTATION_LAYER") == "SEMANTIC_REFERENCE" &&
            Property(doc, "EVIDENCE_STATE") == "UNKNOWN_BLOCKED" &&
            Property(doc, "IS_HARDWARE") == "FALSE" &&
            Property(doc, "IS_OPTICAL_FRAME") == "FALSE" &&
            Property(doc, "FOV_DEFINED") == "FALSE" &&
            Property(doc, "FOV_CALIBRATED") == "FALSE" &&
            Property(doc, "PERCEPTION_IMPLEMENTED") == "FALSE" &&
            Property(doc, "OBSERVATION_VALIDATED") == "FALSE" &&
            Property(doc, "BOM_INCLUDED") == "FALSE" &&
            Property(doc, "SENSOR_MODEL") == "UNKNOWN" &&
            Property(doc, "CAMERA_FOV_REFERENCE") ==
                "LABEL_ONLY_NO_NUMERIC_CONE";
        Check("SENSOR_SEMANTIC_ONLY", pass,
            "layer=" + Property(doc, "REPRESENTATION_LAYER"));
        sw.CloseDoc(doc.GetTitle());
    }

    private static void InspectEndReference(string path)
    {
        IModelDoc2 doc = OpenReadOnly(path, 1);
        bool pass =
            Property(doc, "REPRESENTATION_LAYER") == "SEMANTIC_REFERENCE" &&
            Property(doc, "PHYSICAL_TCP") == "FALSE" &&
            Property(doc, "T_E_TCP") == "UNKNOWN_DISABLED" &&
            Property(doc, "CONTACT_GEOMETRY_ACTIVE") == "FALSE" &&
            Property(doc, "TCP_CONTACT_SPATIAL_FEATURE") == "ABSENT";
        Check("E_VIRTUAL_NONPHYSICAL", pass,
            "T_E_TCP=" + Property(doc, "T_E_TCP"));
        sw.CloseDoc(doc.GetTitle());
    }

    private static void InspectTarget(string partPath, string scenePath)
    {
        IModelDoc2 part = OpenReadOnly(partPath, 1);
        bool partPass =
            Property(part, "REPRESENTATION_LAYER") == "SCENE_REFERENCE" &&
            Property(part, "EVIDENCE_STATE") == "EXCLUDED" &&
            Property(part, "ACTIVE_ASSEMBLY_MEMBER") == "FALSE" &&
            Property(part, "FIXED_MATE") == "FALSE" &&
            Property(part, "CONTACT_ACTIVE") == "FALSE" &&
            Property(part, "RIGID_LOCK") == "FALSE" &&
            Property(part, "CAPTURE_STATE") == "NOT_MODELED" &&
            Property(part, "AUTONOMOUS_CAPTURE") == "FALSE";
        Check("TARGET_PART_EXCLUDED", partPass,
            "state=" + Property(part, "EVIDENCE_STATE"));
        sw.CloseDoc(part.GetTitle());

        IModelDoc2 scene = OpenReadOnly(scenePath, 2);
        IAssemblyDoc assembly = (IAssemblyDoc)scene;
        bool scenePass =
            Components(assembly, true).Count == 2 &&
            Property(scene, "SERVICER_AND_TARGET_RELATION") ==
                "INDEPENDENT_NO_MATES" &&
            Property(scene, "CONTACT_ACTIVE") == "FALSE" &&
            Property(scene, "AUTONOMOUS_CAPTURE") == "FALSE";
        Check("TARGET_SCENE_INDEPENDENT", scenePass,
            "components=" + Components(assembly, true).Count);
        sw.CloseDoc(scene.GetTitle());
    }

    private static void InspectViews(string evidenceDir)
    {
        string manifest = Path.Combine(
            evidenceDir, "review_view_manifest.csv");
        RequireFile(manifest);
        string[] lines = File.ReadAllLines(manifest);
        string[] viewFiles = lines.Skip(1)
            .Where(x => !string.IsNullOrWhiteSpace(x))
            .Select(x => ParseCsvLine(x)[1]).ToArray();
        Check("VIEW_COUNT_AT_LEAST_12", viewFiles.Length >= 12,
            "actual=" + viewFiles.Length);
        Check("VIEW_FILES_PRESENT_NONEMPTY",
            viewFiles.All(x =>
            {
                string p = Path.Combine(evidenceDir, x);
                return File.Exists(p) && new FileInfo(p).Length > 10000;
            }),
            "manifest views=" + viewFiles.Length);
        Check("VIEW_TARGET_PRESENT",
            viewFiles.Contains(
                "10_independent_target_scene.bmp",
                StringComparer.OrdinalIgnoreCase),
            "target scene view");
        Check("VIEW_THREE_ORTHOGRAPHICS",
            new[]
            {
                "02a_front_orthographic.bmp",
                "02b_top_orthographic.bmp",
                "02c_side_orthographic.bmp"
            }.All(x => viewFiles.Contains(x, StringComparer.OrdinalIgnoreCase)),
            "front/top/side");
    }

    private static List<ManifestRecord> ReadManifest(
        string path, string cadRoot)
    {
        return File.ReadAllLines(path).Skip(1)
            .Where(x => !string.IsNullOrWhiteSpace(x))
            .Select(x =>
            {
                string[] fields = ParseCsvLine(x);
                return new ManifestRecord(
                    fields[0],
                    Path.Combine(cadRoot, fields[0].Replace('/', '\\')),
                    fields[2],
                    fields[3]);
            }).ToList();
    }

    private static string[] ParseCsvLine(string line)
    {
        var fields = new List<string>();
        var current = new StringBuilder();
        bool quoted = false;
        for (int i = 0; i < line.Length; i++)
        {
            char c = line[i];
            if (c == '"')
            {
                if (quoted && i + 1 < line.Length && line[i + 1] == '"')
                {
                    current.Append('"');
                    i++;
                }
                else
                {
                    quoted = !quoted;
                }
            }
            else if (c == ',' && !quoted)
            {
                fields.Add(current.ToString());
                current.Clear();
            }
            else
            {
                current.Append(c);
            }
        }
        fields.Add(current.ToString());
        return fields.ToArray();
    }

    private static IModelDoc2 OpenReadOnly(string path, int type)
    {
        RequireFile(path);
        int errors = 0;
        int warnings = 0;
        IModelDoc2 doc = sw.OpenDoc6(path, type, 3, "", ref errors, ref warnings);
        if (doc == null || errors != 0)
        {
            throw new InvalidOperationException(
                "Open failed: " + path + " errors=" + errors +
                " warnings=" + warnings);
        }
        return doc;
    }

    private static List<IComponent2> Components(
        IAssemblyDoc assembly, bool topOnly)
    {
        object value = assembly.GetComponents(topOnly);
        if (!(value is object[]))
        {
            return new List<IComponent2>();
        }
        return ((object[])value).Cast<object>()
            .Select(x => (IComponent2)x).ToList();
    }

    private static bool HasProperty(IModelDoc2 doc, string name)
    {
        string raw;
        string resolved;
        return doc.Extension.CustomPropertyManager[""].Get4(
            name, false, out raw, out resolved);
    }

    private static string Property(IModelDoc2 doc, string name)
    {
        string raw;
        string resolved;
        bool exists = doc.Extension.CustomPropertyManager[""].Get4(
            name, false, out raw, out resolved);
        return exists ? (string.IsNullOrEmpty(resolved) ? raw : resolved) : "";
    }

    private static void Check(string id, bool pass, string detail)
    {
        checks.Add(new CheckResult(id, pass, detail));
        log.AppendLine(
            "CHECK|" + id + "|" + (pass ? "PASS" : "FAIL") + "|" + detail);
    }

    private static void WriteJson(
        string path, IEnumerable<CheckResult> values, bool overall)
    {
        StringBuilder json = new StringBuilder();
        json.AppendLine("{");
        json.AppendLine("  \"schema\": \"a4_b1_native_inspection_v1\",");
        json.AppendLine("  \"status\": \"PROTOTYPE_ENGINEERING_VISUAL\",");
        json.AppendLine("  \"overall\": \"" + (overall ? "PASS" : "FAIL") + "\",");
        json.AppendLine("  \"claim_limit\": \"engineering_visual_only\",");
        json.AppendLine("  \"checks\": [");
        CheckResult[] array = values.ToArray();
        for (int i = 0; i < array.Length; i++)
        {
            json.Append("    {\"id\":\"" + Escape(array[i].Id) +
                        "\",\"result\":\"" +
                        (array[i].Pass ? "PASS" : "FAIL") +
                        "\",\"detail\":\"" + Escape(array[i].Detail) + "\"}");
            json.AppendLine(i == array.Length - 1 ? "" : ",");
        }
        json.AppendLine("  ]");
        json.AppendLine("}");
        File.WriteAllText(path, json.ToString(), new UTF8Encoding(false));
    }

    private static string Escape(string value)
    {
        return (value ?? "").Replace("\\", "\\\\")
            .Replace("\"", "\\\"").Replace("\r", "\\r")
            .Replace("\n", "\\n");
    }

    private static double MaxAbsDifference(double[] actual, double[] expected)
    {
        if (actual == null || expected == null ||
            actual.Length != expected.Length)
        {
            return double.PositiveInfinity;
        }
        double maximum = 0;
        for (int i = 0; i < actual.Length; i++)
        {
            maximum = Math.Max(maximum, Math.Abs(actual[i] - expected[i]));
        }
        return maximum;
    }

    private static string Sha256(string path)
    {
        using (SHA256 algorithm = SHA256.Create())
        using (FileStream stream = File.OpenRead(path))
        {
            return BitConverter.ToString(algorithm.ComputeHash(stream))
                .Replace("-", "").ToLowerInvariant();
        }
    }

    private static void RequireFile(string path)
    {
        if (!File.Exists(path))
        {
            throw new FileNotFoundException("Required file missing", path);
        }
    }

    private sealed class ManifestRecord
    {
        public readonly string RelativePath;
        public readonly string Path;
        public readonly string Sha256;
        public readonly string Type;

        public ManifestRecord(
            string relativePath, string path, string sha256, string type)
        {
            RelativePath = relativePath;
            Path = path;
            Sha256 = sha256;
            Type = type;
        }
    }

    private sealed class CheckResult
    {
        public readonly string Id;
        public readonly bool Pass;
        public readonly string Detail;

        public CheckResult(string id, bool pass, string detail)
        {
            Id = id;
            Pass = pass;
            Detail = detail;
        }
    }

    private sealed class UrdfExpectation
    {
        public readonly Dictionary<string, MatrixTransform> Transforms =
            new Dictionary<string, MatrixTransform>(
                StringComparer.OrdinalIgnoreCase);
        public readonly Dictionary<string, string> ParentJoint =
            new Dictionary<string, string>(
                StringComparer.OrdinalIgnoreCase);
        public readonly Dictionary<string, List<string>> ChildJoints =
            new Dictionary<string, List<string>>(
                StringComparer.OrdinalIgnoreCase);
    }

    private sealed class MatrixTransform
    {
        public readonly double[,] R;
        public readonly double[] T;

        private MatrixTransform(double[,] rotation, double[] translation)
        {
            R = rotation;
            T = translation;
        }

        public static MatrixTransform Identity()
        {
            return new MatrixTransform(
                new double[,]
                {
                    { 1, 0, 0 },
                    { 0, 1, 0 },
                    { 0, 0, 1 }
                },
                new[] { 0.0, 0.0, 0.0 });
        }

        public static MatrixTransform FromXyzRpy(
            double[] xyz, double[] rpy)
        {
            double cr = Math.Cos(rpy[0]);
            double sr = Math.Sin(rpy[0]);
            double cp = Math.Cos(rpy[1]);
            double sp = Math.Sin(rpy[1]);
            double cy = Math.Cos(rpy[2]);
            double sy = Math.Sin(rpy[2]);
            return new MatrixTransform(
                new double[,]
                {
                    { cy * cp, cy * sp * sr - sy * cr,
                               cy * sp * cr + sy * sr },
                    { sy * cp, sy * sp * sr + cy * cr,
                               sy * sp * cr - cy * sr },
                    { -sp, cp * sr, cp * cr }
                },
                xyz);
        }

        public static MatrixTransform Multiply(
            MatrixTransform a, MatrixTransform b)
        {
            double[,] rotation = new double[3, 3];
            double[] translation = new double[3];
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
            return new MatrixTransform(rotation, translation);
        }

        public double[] ToSwArray()
        {
            return new[]
            {
                R[0, 0], R[1, 0], R[2, 0],
                R[0, 1], R[1, 1], R[2, 1],
                R[0, 2], R[1, 2], R[2, 2],
                T[0], T[1], T[2],
                1.0, 0.0, 0.0, 0.0
            };
        }
    }
}
