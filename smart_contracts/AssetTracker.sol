// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract AssetTracker {
    // Asset types
    enum AssetType { PERMANENT, CONSUMABLE, EQUIPMENT, SOFTWARE, FURNITURE }
    
    // Audit status
    enum AuditStatus { PENDING, VERIFIED, DISCREPANCY, LOST }
    
    struct Asset {
        string assetId;
        string name;
        string description;
        string location;
        string department;        // Changed from assignedTo to department
        AssetType assetType;      // New: Type of asset
        uint256 purchaseDate;
        uint256 lastMaintenance;
        uint256 lastAudit;        // New: Last audit timestamp
        uint256 nextAuditDue;     // New: Next audit due date
        uint256 auditPeriodicity; // New: Audit frequency in days
        bool isActive;
        uint256 createdAt;
        uint256 quantity;         // New: For consumable items
        uint256 unitCost;         // New: Cost per unit
        string supplier;          // New: Supplier information
        string warrantyExpiry;    // New: Warranty expiry date
    }
    
    struct MaintenanceLog {
        uint256 timestamp;
        string description;
        string performedBy;
        uint256 cost;
        string partsReplaced;     // New: Parts replaced during maintenance
        string nextMaintenanceDue; // New: Next maintenance due date
    }
    
    struct AuditLog {
        uint256 timestamp;
        string action;
        string performedBy;
        string details;
        AuditStatus status;       // New: Audit status
        string locationVerified;  // New: Location where item was found
        bool itemPresent;         // New: Whether item was physically present
        string remarks;           // New: Additional remarks
    }
    
    struct Department {
        string name;
        string manager;
        string contactInfo;
        bool isActive;
        uint256 createdAt;
    }
    
    // Asset mapping: assetId => Asset
    mapping(string => Asset) public assets;
    
    // Department mapping: departmentName => Department
    mapping(string => Department) public departments;
    
    // Maintenance logs: assetId => MaintenanceLog[]
    mapping(string => MaintenanceLog[]) public maintenanceLogs;
    
    // Audit logs: assetId => AuditLog[]
    mapping(string => AuditLog[]) public auditLogs;
    
    // Department assets: departmentName => assetId[]
    mapping(string => string[]) public departmentAssets;
    
    // Array to keep track of all asset IDs
    string[] public assetIds;
    
    // Array to keep track of all departments
    string[] public departmentNames;
    
    // Events
    event AssetAdded(string assetId, string name, string department, AssetType assetType, address indexed addedBy);
    event MaintenanceLogged(string assetId, string description, address indexed loggedBy);
    event AuditLogged(string assetId, string action, AuditStatus status, address indexed loggedBy);
    event AssetUpdated(string assetId, string field, address indexed updatedBy);
    event DepartmentAdded(string departmentName, string manager, address indexed addedBy);
    event AssetAudited(string assetId, AuditStatus status, string performedBy, address indexed auditedBy);
    
    // Modifier to check if asset exists
    modifier assetExists(string memory assetId) {
        require(assets[assetId].createdAt != 0, "Asset does not exist");
        _;
    }
    
    // Modifier to check if department exists
    modifier departmentExists(string memory departmentName) {
        require(departments[departmentName].createdAt != 0, "Department does not exist");
        _;
    }
    
    // Add a new department
    function addDepartment(
        string memory name,
        string memory manager,
        string memory contactInfo
    ) public {
        require(departments[name].createdAt == 0, "Department already exists");
        
        departments[name] = Department({
            name: name,
            manager: manager,
            contactInfo: contactInfo,
            isActive: true,
            createdAt: block.timestamp
        });
        
        departmentNames.push(name);
        
        emit DepartmentAdded(name, manager, msg.sender);
    }
    
    // Add a new asset
    function addAsset(
        string memory assetId,
        string memory name,
        string memory description,
        string memory location,
        string memory department,
        AssetType assetType,
        uint256 purchaseDate,
        uint256 auditPeriodicity,
        uint256 quantity,
        uint256 unitCost,
        string memory supplier,
        string memory warrantyExpiry
    ) public departmentExists(department) {
        require(assets[assetId].createdAt == 0, "Asset already exists");
        
        uint256 nextAuditDue = block.timestamp + (auditPeriodicity * 1 days);
        
        assets[assetId] = Asset({
            assetId: assetId,
            name: name,
            description: description,
            location: location,
            department: department,
            assetType: assetType,
            purchaseDate: purchaseDate,
            lastMaintenance: 0,
            lastAudit: 0,
            nextAuditDue: nextAuditDue,
            auditPeriodicity: auditPeriodicity,
            isActive: true,
            createdAt: block.timestamp,
            quantity: quantity,
            unitCost: unitCost,
            supplier: supplier,
            warrantyExpiry: warrantyExpiry
        });
        
        assetIds.push(assetId);
        departmentAssets[department].push(assetId);
        
        // Add initial audit log
        auditLogs[assetId].push(AuditLog({
            timestamp: block.timestamp,
            action: "Asset Created",
            performedBy: "Admin",
            details: "Asset registered in the system",
            status: AuditStatus.PENDING,
            locationVerified: location,
            itemPresent: true,
            remarks: "Initial registration"
        }));
        
        emit AssetAdded(assetId, name, department, assetType, msg.sender);
    }
    
    // Get asset details
    function getAsset(string memory assetId) public view returns (Asset memory) {
        return assets[assetId];
    }
    
    // Get all asset IDs
    function getAllAssetIds() public view returns (string[] memory) {
        return assetIds;
    }
    
    // Get assets by department
    function getAssetsByDepartment(string memory department) public view returns (string[] memory) {
        return departmentAssets[department];
    }
    
    // Get all departments
    function getAllDepartments() public view returns (string[] memory) {
        return departmentNames;
    }
    
    // Log maintenance
    function logMaintenance(
        string memory assetId,
        string memory description,
        string memory performedBy,
        uint256 cost,
        string memory partsReplaced,
        string memory nextMaintenanceDue
    ) public assetExists(assetId) {
        maintenanceLogs[assetId].push(MaintenanceLog({
            timestamp: block.timestamp,
            description: description,
            performedBy: performedBy,
            cost: cost,
            partsReplaced: partsReplaced,
            nextMaintenanceDue: nextMaintenanceDue
        }));
        
        // Update last maintenance date
        assets[assetId].lastMaintenance = block.timestamp;
        
        // Add audit log
        auditLogs[assetId].push(AuditLog({
            timestamp: block.timestamp,
            action: "Maintenance Logged",
            performedBy: performedBy,
            details: description,
            status: AuditStatus.VERIFIED,
            locationVerified: assets[assetId].location,
            itemPresent: true,
            remarks: "Maintenance completed"
        }));
        
        emit MaintenanceLogged(assetId, description, msg.sender);
    }
    
    // Perform asset audit
    function performAudit(
        string memory assetId,
        string memory performedBy,
        bool itemPresent,
        string memory locationVerified,
        string memory remarks
    ) public assetExists(assetId) {
        AuditStatus status;
        
        if (itemPresent) {
            status = AuditStatus.VERIFIED;
        } else {
            status = AuditStatus.DISCREPANCY;
        }
        
        auditLogs[assetId].push(AuditLog({
            timestamp: block.timestamp,
            action: "Asset Audit",
            performedBy: performedBy,
            details: "Periodic audit performed",
            status: status,
            locationVerified: locationVerified,
            itemPresent: itemPresent,
            remarks: remarks
        }));
        
        // Update last audit and next audit due
        assets[assetId].lastAudit = block.timestamp;
        assets[assetId].nextAuditDue = block.timestamp + (assets[assetId].auditPeriodicity * 1 days);
        
        // Update location if changed
        if (keccak256(abi.encodePacked(locationVerified)) != keccak256(abi.encodePacked(assets[assetId].location))) {
            assets[assetId].location = locationVerified;
        }
        
        emit AssetAudited(assetId, status, performedBy, msg.sender);
    }
    
    // Get maintenance logs for an asset
    function getMaintenanceLogs(string memory assetId) public view returns (MaintenanceLog[] memory) {
        return maintenanceLogs[assetId];
    }
    
    // Get audit logs for an asset
    function getAuditLogs(string memory assetId) public view returns (AuditLog[] memory) {
        return auditLogs[assetId];
    }
    
    // Get assets due for audit
    function getAssetsDueForAudit() public view returns (string[] memory) {
        string[] memory dueAssets = new string[](assetIds.length);
        uint256 count = 0;
        
        for (uint256 i = 0; i < assetIds.length; i++) {
            if (assets[assetIds[i]].nextAuditDue <= block.timestamp && assets[assetIds[i]].isActive) {
                dueAssets[count] = assetIds[i];
                count++;
            }
        }
        
        // Resize array to actual count
        string[] memory result = new string[](count);
        for (uint256 i = 0; i < count; i++) {
            result[i] = dueAssets[i];
        }
        
        return result;
    }
    
    // Update asset details
    function updateAsset(
        string memory assetId,
        string memory name,
        string memory description,
        string memory location,
        string memory department
    ) public assetExists(assetId) {
        assets[assetId].name = name;
        assets[assetId].description = description;
        assets[assetId].location = location;
        assets[assetId].department = department;
        
        // Add audit log
        auditLogs[assetId].push(AuditLog({
            timestamp: block.timestamp,
            action: "Asset Updated",
            performedBy: "Admin",
            details: "Asset details modified",
            status: AuditStatus.VERIFIED,
            locationVerified: location,
            itemPresent: true,
            remarks: "Details updated"
        }));
        
        emit AssetUpdated(assetId, "details", msg.sender);
    }
    
    // Update audit periodicity
    function updateAuditPeriodicity(
        string memory assetId,
        uint256 newPeriodicity
    ) public assetExists(assetId) {
        assets[assetId].auditPeriodicity = newPeriodicity;
        assets[assetId].nextAuditDue = block.timestamp + (newPeriodicity * 1 days);
        
        // Add audit log
        auditLogs[assetId].push(AuditLog({
            timestamp: block.timestamp,
            action: "Audit Periodicity Updated",
            performedBy: "Admin",
            details: "Audit frequency changed",
            status: AuditStatus.VERIFIED,
            locationVerified: assets[assetId].location,
            itemPresent: true,
            remarks: "Periodicity updated"
        }));
        
        emit AssetUpdated(assetId, "audit_periodicity", msg.sender);
    }
    
    // Deactivate asset
    function deactivateAsset(string memory assetId) public assetExists(assetId) {
        assets[assetId].isActive = false;
        
        // Add audit log
        auditLogs[assetId].push(AuditLog({
            timestamp: block.timestamp,
            action: "Asset Deactivated",
            performedBy: "Admin",
            details: "Asset marked as inactive",
            status: AuditStatus.VERIFIED,
            locationVerified: assets[assetId].location,
            itemPresent: true,
            remarks: "Asset deactivated"
        }));
        
        emit AssetUpdated(assetId, "status", msg.sender);
    }
    
    // Activate asset
    function activateAsset(string memory assetId) public assetExists(assetId) {
        assets[assetId].isActive = true;
        
        // Add audit log
        auditLogs[assetId].push(AuditLog({
            timestamp: block.timestamp,
            action: "Asset Activated",
            performedBy: "Admin",
            details: "Asset marked as active",
            status: AuditStatus.VERIFIED,
            locationVerified: assets[assetId].location,
            itemPresent: true,
            remarks: "Asset activated"
        }));
        
        emit AssetUpdated(assetId, "status", msg.sender);
    }
    
    // Get asset count
    function getAssetCount() public view returns (uint256) {
        return assetIds.length;
    }
    
    // Get department count
    function getDepartmentCount() public view returns (uint256) {
        return departmentNames.length;
    }
    
    // Get assets by type
    function getAssetsByType(AssetType assetType) public view returns (string[] memory) {
        string[] memory typeAssets = new string[](assetIds.length);
        uint256 count = 0;
        
        for (uint256 i = 0; i < assetIds.length; i++) {
            if (assets[assetIds[i]].assetType == assetType && assets[assetIds[i]].isActive) {
                typeAssets[count] = assetIds[i];
                count++;
            }
        }
        
        // Resize array to actual count
        string[] memory result = new string[](count);
        for (uint256 i = 0; i < count; i++) {
            result[i] = typeAssets[i];
        }
        
        return result;
    }
}
