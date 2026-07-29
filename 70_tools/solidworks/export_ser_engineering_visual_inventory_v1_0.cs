using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading;
using SolidWorks.Interop.sldworks;

public static class SerEngineeringVisualV1InventoryExporter
{
    private static ISldWorks sw;
    private static string cadRoot;
    private static readonly List<DocumentRecord> documents =
        new List<DocumentRecord>();
    private static readonly List<PropertyRecord> properties =
        new List<PropertyRecord>();
    private static readonly List<FeatureRecord> features =
        new List<FeatureRecord>();
    private static readonly List<ComponentRecord> components =
        new List<ComponentRecord>();

    public static string Run(string projectRoot)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentUICulture = CultureInfo.InvariantCulture;
        documents.Clear();
        properties.Clear();
        features.Clear();
        components.Clear();

        cadRoot = Path.Combine(
            projectRoot, "20_engineering", "cad",
            "Space_Embodied_Robot_CAD_V1_0");
        string evidenceDir = Path.Combine(cadRoot, "evidence");
        string manifestPath = Path.Combine(
            evidenceDir, "native_component_manifest.csv");
        RequireFile(manifestPath);
        List<ManifestRecord> manifest = ReadManifest(manifestPath);

        sw = (ISldWorks)Activator.CreateInstance(
            Type.GetTypeFromProgID("SldWorks.Application"));
        sw.Visible = true;
        sw.CommandInProgress = true;
        string version = sw.RevisionNumber();

        try
        {
            foreach (ManifestRecord record in manifest)
            {
                Inspect(record);
            }
        }
        finally
        {
            sw.CommandInProgress = false;
            sw.ExitApp();
            Thread.Sleep(1500);
        }

        WriteDocumentInventory(Path.Combine(
            evidenceDir, "native_document_inventory.csv"));
        WritePropertyInventory(Path.Combine(
            evidenceDir, "native_property_inventory.csv"));
        WriteFeatureInventory(Path.Combine(
            evidenceDir, "native_feature_inventory.csv"));
        WriteComponentInventory(Path.Combine(
            evidenceDir, "assembly_component_inventory.csv"));

        string[] objectIds = documents.Select(x => x.ObjectId).ToArray();
        bool objectIdsPresent = objectIds.All(
            x => !string.IsNullOrWhiteSpace(x));
        bool objectIdsUnique =
            objectIds.Distinct(StringComparer.OrdinalIgnoreCase).Count() ==
            objectIds.Length;
        HashSet<string> idSet = new HashSet<string>(
            objectIds, StringComparer.OrdinalIgnoreCase);
        HashSet<string> conceptualParents = new HashSet<string>(
            new[] { "front_task_bay", "rear_service_bay" },
            StringComparer.OrdinalIgnoreCase);
        bool parentClosure = documents.All(
            x => x.ParentId.Equals(
                     "NONE", StringComparison.OrdinalIgnoreCase) ||
                 idSet.Contains(x.ParentId) ||
                 conceptualParents.Contains(x.ParentId));
        bool componentRefs = components.All(
            x => x.SourceExists && !string.IsNullOrWhiteSpace(x.ObjectId));
        bool longitudinal = features.Any(
            x => x.FeatureName.Equals(
                "LONGITUDINAL_MEMBERS_4X",
                StringComparison.OrdinalIgnoreCase));
        int rings = features.Count(
            x => x.FeatureName.StartsWith(
                "TRANSVERSE_FRAME_RING_",
                StringComparison.OrdinalIgnoreCase) &&
                 !x.FeatureName.EndsWith(
                     "_SKETCH", StringComparison.OrdinalIgnoreCase));
        bool bayDecks =
            features.Any(x => x.FeatureName.Equals(
                "REAR_MIDDLE_EQUIPMENT_DECK",
                StringComparison.OrdinalIgnoreCase)) &&
            features.Any(x => x.FeatureName.Equals(
                "MIDDLE_FRONT_EQUIPMENT_DECK",
                StringComparison.OrdinalIgnoreCase));
        bool masterFrames = new[]
        {
            "CS_S", "CS_M", "CS_A0"
        }.All(name => features.Any(
            x => x.FeatureName.Equals(
                name, StringComparison.OrdinalIgnoreCase)));
        bool allPass =
            documents.Count == 32 &&
            objectIdsPresent &&
            objectIdsUnique &&
            parentClosure &&
            componentRefs &&
            longitudinal &&
            rings == 4 &&
            bayDecks &&
            masterFrames;

        StringBuilder json = new StringBuilder();
        json.AppendLine("{");
        json.AppendLine(
            "  \"schema\": \"a4_b1_native_inventory_validation_v1\",");
        json.AppendLine(
            "  \"solidworks_version\": \"" + Escape(version) + "\",");
        json.AppendLine(
            "  \"overall\": \"" + (allPass ? "PASS" : "FAIL") + "\",");
        json.AppendLine(
            "  \"document_count\": " + documents.Count + ",");
        json.AppendLine(
            "  \"property_record_count\": " + properties.Count + ",");
        json.AppendLine(
            "  \"feature_record_count\": " + features.Count + ",");
        json.AppendLine(
            "  \"assembly_component_record_count\": " +
            components.Count + ",");
        json.AppendLine("  \"checks\": {");
        json.AppendLine(
            "    \"object_ids_present\": " +
            Bool(objectIdsPresent) + ",");
        json.AppendLine(
            "    \"object_ids_globally_unique\": " +
            Bool(objectIdsUnique) + ",");
        json.AppendLine(
            "    \"parent_id_closure\": " + Bool(parentClosure) + ",");
        json.AppendLine(
            "    \"conceptual_parent_ids_allowed\": " +
            "\"front_task_bay|rear_service_bay\",");
        json.AppendLine(
            "    \"component_references_resolved\": " +
            Bool(componentRefs) + ",");
        json.AppendLine(
            "    \"longitudinal_members_named_feature\": " +
            Bool(longitudinal) + ",");
        json.AppendLine(
            "    \"transverse_frame_ring_count\": " + rings + ",");
        json.AppendLine(
            "    \"three_bay_boundary_decks_named\": " +
            Bool(bayDecks) + ",");
        json.AppendLine(
            "    \"master_frames_S_M_A0_named\": " +
            Bool(masterFrames));
        json.AppendLine("  },");
        json.AppendLine(
            "  \"claim_limit\": \"inventory_and_traceability_only\"");
        json.AppendLine("}");
        File.WriteAllText(
            Path.Combine(evidenceDir, "inventory_validation.json"),
            json.ToString(), new UTF8Encoding(false));

        string result =
            "RESULT|" + (allPass ? "PASS" : "FAIL") +
            System.Environment.NewLine +
            "DOCUMENTS|" + documents.Count +
            System.Environment.NewLine +
            "PROPERTY_RECORDS|" + properties.Count +
            System.Environment.NewLine +
            "FEATURE_RECORDS|" + features.Count +
            System.Environment.NewLine +
            "ASSEMBLY_COMPONENT_RECORDS|" + components.Count +
            System.Environment.NewLine +
            "OBJECT_IDS_UNIQUE|" + objectIdsUnique +
            System.Environment.NewLine +
            "PARENT_ID_CLOSURE|" + parentClosure +
            System.Environment.NewLine +
            "LONGITUDINAL_FEATURE|" + longitudinal +
            System.Environment.NewLine +
            "TRANSVERSE_RINGS|" + rings +
            System.Environment.NewLine +
            "THREE_BAY_DECKS|" + bayDecks +
            System.Environment.NewLine;
        File.WriteAllText(
            Path.Combine(evidenceDir, "inventory_export.log"),
            result, new UTF8Encoding(false));
        return result;
    }

    private static void Inspect(ManifestRecord record)
    {
        int type = record.Type == "ASSEMBLY" ? 2 : 1;
        int errors = 0;
        int warnings = 0;
        IModelDoc2 doc = sw.OpenDoc6(
            record.Path, type, 3, "", ref errors, ref warnings);
        if (doc == null || errors != 0)
        {
            throw new InvalidOperationException(
                "Inventory open failed: " + record.RelativePath +
                " errors=" + errors + " warnings=" + warnings);
        }

        CustomPropertyManager manager =
            doc.Extension.CustomPropertyManager[""];
        Dictionary<string, string> values =
            new Dictionary<string, string>(
                StringComparer.OrdinalIgnoreCase);
        object nameObject = manager.GetNames();
        if (nameObject is object[])
        {
            foreach (object value in (object[])nameObject)
            {
                string name = Convert.ToString(
                    value, CultureInfo.InvariantCulture);
                string raw;
                string resolved;
                manager.Get4(name, false, out raw, out resolved);
                values[name] = string.IsNullOrEmpty(resolved)
                    ? raw : resolved;
                properties.Add(new PropertyRecord(
                    record.RelativePath,
                    Property(manager, "OBJECT_ID"),
                    name, raw, resolved));
            }
        }
        else if (nameObject is string[])
        {
            foreach (string name in (string[])nameObject)
            {
                string raw;
                string resolved;
                manager.Get4(name, false, out raw, out resolved);
                values[name] = string.IsNullOrEmpty(resolved)
                    ? raw : resolved;
                properties.Add(new PropertyRecord(
                    record.RelativePath,
                    Property(manager, "OBJECT_ID"),
                    name, raw, resolved));
            }
        }

        int featureCount = 0;
        for (IFeature feature = (IFeature)doc.FirstFeature();
             feature != null;
             feature = (IFeature)feature.GetNextFeature())
        {
            featureCount++;
            features.Add(new FeatureRecord(
                record.RelativePath,
                Property(manager, "OBJECT_ID"),
                feature.Name,
                feature.GetTypeName2()));
        }

        double[] box;
        int solidBodyCount = 0;
        if (type == 1)
        {
            IPartDoc part = (IPartDoc)doc;
            box = (double[])part.GetPartBox(true);
            object bodyObject = part.GetBodies2(0, true);
            solidBodyCount = bodyObject is object[]
                ? ((object[])bodyObject).Length : 0;
        }
        else
        {
            IAssemblyDoc assembly = (IAssemblyDoc)doc;
            box = (double[])assembly.GetBox(0);
            foreach (IComponent2 component in Components(assembly))
            {
                string sourcePath = component.GetPathName();
                IModelDoc2 sourceDoc = component.GetModelDoc2() as IModelDoc2;
                string objectId = sourceDoc == null
                    ? "" : Property(
                        sourceDoc.Extension.CustomPropertyManager[""],
                        "OBJECT_ID");
                string parentId = sourceDoc == null
                    ? "" : Property(
                        sourceDoc.Extension.CustomPropertyManager[""],
                        "PARENT_ID");
                double[] transform = component.Transform2 == null
                    ? null : (double[])component.Transform2.ArrayData;
                components.Add(new ComponentRecord(
                    record.RelativePath,
                    Property(manager, "OBJECT_ID"),
                    component.Name2,
                    sourcePath,
                    RelativeIfInside(sourcePath),
                    objectId,
                    parentId,
                    File.Exists(sourcePath),
                    component.IsFixed(),
                    Format(transform)));
            }
        }

        documents.Add(new DocumentRecord(
            record.RelativePath,
            record.Type,
            Property(manager, "OBJECT_ID"),
            Property(manager, "PARENT_ID"),
            Property(manager, "STATUS"),
            Property(manager, "PROFILE"),
            Property(manager, "REPRESENTATION_LAYER"),
            Property(manager, "EVIDENCE_STATE"),
            Property(manager, "SOURCE_REFERENCE"),
            Property(manager, "SOURCE_SHA256"),
            Property(manager, "FRAME_ID"),
            Property(manager, "SEMANTIC_ROLE"),
            Property(manager, "MASS_OWNER"),
            Property(manager, "MASS_CONTRIBUTION"),
            Property(manager, "NO_DYNAMICS_USE"),
            Property(manager, "CLAIM_LIMIT"),
            Property(manager, "BLOCKED_CONSUMERS"),
            Property(manager, "MANUFACTURING_AUTHORITY"),
            Property(manager, "EXECUTION_AUTHORITY"),
            Property(manager, "TARGET_INCLUDED"),
            Property(manager, "VENDOR_STEP_USED"),
            box, solidBodyCount, featureCount, values.Count));
        sw.CloseDoc(doc.GetTitle());
    }

    private static List<IComponent2> Components(IAssemblyDoc assembly)
    {
        object value = assembly.GetComponents(true);
        return value is object[]
            ? ((object[])value).Cast<object>()
                .Select(x => (IComponent2)x).ToList()
            : new List<IComponent2>();
    }

    private static string Property(
        CustomPropertyManager manager, string name)
    {
        string raw;
        string resolved;
        bool exists = manager.Get4(
            name, false, out raw, out resolved);
        return exists
            ? (string.IsNullOrEmpty(resolved) ? raw : resolved)
            : "";
    }

    private static void WriteDocumentInventory(string path)
    {
        StringBuilder csv = new StringBuilder();
        csv.AppendLine(
            "relative_path,doc_type,object_id,parent_id,status,profile," +
            "representation_layer,evidence_state,source_reference," +
            "source_sha256,frame_id,semantic_role,mass_owner," +
            "mass_contribution,no_dynamics_use,claim_limit," +
            "blocked_consumers,manufacturing_authority," +
            "execution_authority,target_included,vendor_step_used," +
            "bbox_min_x_m,bbox_min_y_m,bbox_min_z_m,bbox_max_x_m," +
            "bbox_max_y_m,bbox_max_z_m,size_x_m,size_y_m,size_z_m," +
            "solid_body_count,feature_count,property_count");
        foreach (DocumentRecord x in documents.OrderBy(
            x => x.RelativePath, StringComparer.OrdinalIgnoreCase))
        {
            double[] b = x.Box ?? new double[6];
            csv.AppendLine(string.Join(",", new[]
            {
                Csv(x.RelativePath), Csv(x.Type), Csv(x.ObjectId),
                Csv(x.ParentId), Csv(x.Status), Csv(x.Profile),
                Csv(x.Layer), Csv(x.EvidenceState), Csv(x.SourceReference),
                Csv(x.SourceSha256), Csv(x.FrameId), Csv(x.SemanticRole),
                Csv(x.MassOwner), Csv(x.MassContribution),
                Csv(x.NoDynamicsUse), Csv(x.ClaimLimit),
                Csv(x.BlockedConsumers), Csv(x.ManufacturingAuthority),
                Csv(x.ExecutionAuthority), Csv(x.TargetIncluded),
                Csv(x.VendorStepUsed),
                Number(b, 0), Number(b, 1), Number(b, 2),
                Number(b, 3), Number(b, 4), Number(b, 5),
                Size(b, 0, 3), Size(b, 1, 4), Size(b, 2, 5),
                x.SolidBodyCount.ToString(CultureInfo.InvariantCulture),
                x.FeatureCount.ToString(CultureInfo.InvariantCulture),
                x.PropertyCount.ToString(CultureInfo.InvariantCulture)
            }));
        }
        File.WriteAllText(path, csv.ToString(), new UTF8Encoding(false));
    }

    private static void WritePropertyInventory(string path)
    {
        StringBuilder csv = new StringBuilder();
        csv.AppendLine(
            "relative_path,object_id,property_name,raw_value,resolved_value");
        foreach (PropertyRecord x in properties.OrderBy(
            x => x.RelativePath, StringComparer.OrdinalIgnoreCase)
            .ThenBy(x => x.Name, StringComparer.OrdinalIgnoreCase))
        {
            csv.AppendLine(
                Csv(x.RelativePath) + "," + Csv(x.ObjectId) + "," +
                Csv(x.Name) + "," + Csv(x.Raw) + "," + Csv(x.Resolved));
        }
        File.WriteAllText(path, csv.ToString(), new UTF8Encoding(false));
    }

    private static void WriteFeatureInventory(string path)
    {
        StringBuilder csv = new StringBuilder();
        csv.AppendLine("relative_path,object_id,feature_name,feature_type");
        foreach (FeatureRecord x in features.OrderBy(
            x => x.RelativePath, StringComparer.OrdinalIgnoreCase)
            .ThenBy(x => x.FeatureName, StringComparer.OrdinalIgnoreCase))
        {
            csv.AppendLine(
                Csv(x.RelativePath) + "," + Csv(x.ObjectId) + "," +
                Csv(x.FeatureName) + "," + Csv(x.FeatureType));
        }
        File.WriteAllText(path, csv.ToString(), new UTF8Encoding(false));
    }

    private static void WriteComponentInventory(string path)
    {
        StringBuilder csv = new StringBuilder();
        csv.AppendLine(
            "assembly_relative_path,assembly_object_id,component_instance," +
            "source_absolute_path,source_relative_path,object_id,parent_id," +
            "source_exists,fixed_for_static_review,transform_16");
        foreach (ComponentRecord x in components.OrderBy(
            x => x.AssemblyRelativePath,
            StringComparer.OrdinalIgnoreCase).ThenBy(
            x => x.Instance, StringComparer.OrdinalIgnoreCase))
        {
            csv.AppendLine(
                Csv(x.AssemblyRelativePath) + "," +
                Csv(x.AssemblyObjectId) + "," + Csv(x.Instance) + "," +
                Csv(x.SourceAbsolutePath) + "," +
                Csv(x.SourceRelativePath) + "," + Csv(x.ObjectId) + "," +
                Csv(x.ParentId) + "," +
                x.SourceExists.ToString().ToLowerInvariant() + "," +
                x.Fixed.ToString().ToLowerInvariant() + "," +
                Csv(x.Transform));
        }
        File.WriteAllText(path, csv.ToString(), new UTF8Encoding(false));
    }

    private static List<ManifestRecord> ReadManifest(string path)
    {
        return File.ReadAllLines(path).Skip(1)
            .Where(x => !string.IsNullOrWhiteSpace(x))
            .Select(x =>
            {
                string[] fields = ParseCsvLine(x);
                string relative = fields[0];
                return new ManifestRecord(
                    relative,
                    Path.Combine(
                        cadRoot, relative.Replace('/', '\\')),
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
                if (quoted && i + 1 < line.Length &&
                    line[i + 1] == '"')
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

    private static string RelativeIfInside(string path)
    {
        string prefix = cadRoot.TrimEnd('\\') + "\\";
        return path.StartsWith(
            prefix, StringComparison.OrdinalIgnoreCase)
            ? path.Substring(prefix.Length).Replace('\\', '/')
            : "";
    }

    private static string Format(double[] values)
    {
        return values == null
            ? ""
            : string.Join(";", values.Select(
                x => x.ToString("R", CultureInfo.InvariantCulture)));
    }

    private static string Number(double[] box, int index)
    {
        return box == null || box.Length <= index
            ? ""
            : box[index].ToString("R", CultureInfo.InvariantCulture);
    }

    private static string Size(double[] box, int min, int max)
    {
        return box == null || box.Length <= max
            ? ""
            : (box[max] - box[min]).ToString(
                "R", CultureInfo.InvariantCulture);
    }

    private static string Csv(string value)
    {
        return "\"" + (value ?? "").Replace("\"", "\"\"") + "\"";
    }

    private static string Bool(bool value)
    {
        return value ? "true" : "false";
    }

    private static string Escape(string value)
    {
        return (value ?? "").Replace("\\", "\\\\")
            .Replace("\"", "\\\"").Replace("\r", "\\r")
            .Replace("\n", "\\n");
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
        public readonly string Type;
        public ManifestRecord(string relativePath, string path, string type)
        {
            RelativePath = relativePath;
            Path = path;
            Type = type;
        }
    }

    private sealed class DocumentRecord
    {
        public readonly string RelativePath;
        public readonly string Type;
        public readonly string ObjectId;
        public readonly string ParentId;
        public readonly string Status;
        public readonly string Profile;
        public readonly string Layer;
        public readonly string EvidenceState;
        public readonly string SourceReference;
        public readonly string SourceSha256;
        public readonly string FrameId;
        public readonly string SemanticRole;
        public readonly string MassOwner;
        public readonly string MassContribution;
        public readonly string NoDynamicsUse;
        public readonly string ClaimLimit;
        public readonly string BlockedConsumers;
        public readonly string ManufacturingAuthority;
        public readonly string ExecutionAuthority;
        public readonly string TargetIncluded;
        public readonly string VendorStepUsed;
        public readonly double[] Box;
        public readonly int SolidBodyCount;
        public readonly int FeatureCount;
        public readonly int PropertyCount;

        public DocumentRecord(
            string relativePath, string type, string objectId,
            string parentId, string status, string profile, string layer,
            string evidenceState, string sourceReference,
            string sourceSha256, string frameId, string semanticRole,
            string massOwner, string massContribution,
            string noDynamicsUse, string claimLimit,
            string blockedConsumers, string manufacturingAuthority,
            string executionAuthority, string targetIncluded,
            string vendorStepUsed, double[] box, int solidBodyCount,
            int featureCount, int propertyCount)
        {
            RelativePath = relativePath;
            Type = type;
            ObjectId = objectId;
            ParentId = parentId;
            Status = status;
            Profile = profile;
            Layer = layer;
            EvidenceState = evidenceState;
            SourceReference = sourceReference;
            SourceSha256 = sourceSha256;
            FrameId = frameId;
            SemanticRole = semanticRole;
            MassOwner = massOwner;
            MassContribution = massContribution;
            NoDynamicsUse = noDynamicsUse;
            ClaimLimit = claimLimit;
            BlockedConsumers = blockedConsumers;
            ManufacturingAuthority = manufacturingAuthority;
            ExecutionAuthority = executionAuthority;
            TargetIncluded = targetIncluded;
            VendorStepUsed = vendorStepUsed;
            Box = box;
            SolidBodyCount = solidBodyCount;
            FeatureCount = featureCount;
            PropertyCount = propertyCount;
        }
    }

    private sealed class PropertyRecord
    {
        public readonly string RelativePath;
        public readonly string ObjectId;
        public readonly string Name;
        public readonly string Raw;
        public readonly string Resolved;
        public PropertyRecord(
            string relativePath, string objectId, string name,
            string raw, string resolved)
        {
            RelativePath = relativePath;
            ObjectId = objectId;
            Name = name;
            Raw = raw;
            Resolved = resolved;
        }
    }

    private sealed class FeatureRecord
    {
        public readonly string RelativePath;
        public readonly string ObjectId;
        public readonly string FeatureName;
        public readonly string FeatureType;
        public FeatureRecord(
            string relativePath, string objectId,
            string featureName, string featureType)
        {
            RelativePath = relativePath;
            ObjectId = objectId;
            FeatureName = featureName;
            FeatureType = featureType;
        }
    }

    private sealed class ComponentRecord
    {
        public readonly string AssemblyRelativePath;
        public readonly string AssemblyObjectId;
        public readonly string Instance;
        public readonly string SourceAbsolutePath;
        public readonly string SourceRelativePath;
        public readonly string ObjectId;
        public readonly string ParentId;
        public readonly bool SourceExists;
        public readonly bool Fixed;
        public readonly string Transform;

        public ComponentRecord(
            string assemblyRelativePath, string assemblyObjectId,
            string instance, string sourceAbsolutePath,
            string sourceRelativePath, string objectId, string parentId,
            bool sourceExists, bool isFixed, string transform)
        {
            AssemblyRelativePath = assemblyRelativePath;
            AssemblyObjectId = assemblyObjectId;
            Instance = instance;
            SourceAbsolutePath = sourceAbsolutePath;
            SourceRelativePath = sourceRelativePath;
            ObjectId = objectId;
            ParentId = parentId;
            SourceExists = sourceExists;
            Fixed = isFixed;
            Transform = transform;
        }
    }
}
