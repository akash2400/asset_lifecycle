from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_from_directory
import os
import time
from datetime import datetime
from blockchain.blockchain_utils import BlockchainManager
from blockchain.mock_blockchain import MockBlockchainManager
from blockchain.qr_utils import QRCodeGenerator

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Initialize blockchain manager and QR generator
try:
    # Try real blockchain first, fall back to mock
    blockchain_manager = BlockchainManager()
    print("✅ Real blockchain connection established")
except Exception as e:
    print(f"⚠️  Real blockchain connection failed: {e}")
    print("🔄 Falling back to mock blockchain for prototype")
    try:
        blockchain_manager = MockBlockchainManager()
        print("✅ Mock blockchain initialized")
    except Exception as mock_e:
        print(f"❌ Mock blockchain failed: {mock_e}")
        blockchain_manager = None

try:
    qr_generator = QRCodeGenerator()
    print("✅ QR code generator initialized")
except Exception as e:
    print(f"❌ QR code generator failed: {e}")
    qr_generator = None

@app.route('/')
def index():
    """Main dashboard page"""
    if not blockchain_manager:
        flash("Blockchain connection not available. Please start Ganache.", "error")
        return render_template('dashboard.html', assets=[], error=True)
    
    try:
        success, assets = blockchain_manager.get_all_assets()
        if success:
            # Format assets for display
            formatted_assets = []
            for asset in assets:
                formatted_asset = {
                    'assetId': asset[0],
                    'name': asset[1],
                    'description': asset[2],
                    'location': asset[3],
                    'department': asset[4],
                    'assetType': blockchain_manager.get_asset_type_name(asset[5]) if hasattr(blockchain_manager, 'get_asset_type_name') else 'UNKNOWN',
                    'purchaseDate': blockchain_manager.format_timestamp(asset[6]) if asset[6] > 0 else 'N/A',
                    'lastMaintenance': blockchain_manager.format_timestamp(asset[7]) if asset[7] > 0 else 'Never',
                    'lastAudit': blockchain_manager.format_timestamp(asset[8]) if asset[8] > 0 else 'Never',
                    'nextAuditDue': blockchain_manager.format_timestamp(asset[9]) if asset[9] > 0 else 'N/A',
                    'auditPeriodicity': asset[10],
                    'isActive': asset[11],
                    'createdAt': blockchain_manager.format_timestamp(asset[12]),
                    'unitCostInRupees': asset[13],
                    'supplier': asset[14],
                    'warrantyExpiry': asset[15]
                }
                formatted_assets.append(formatted_asset)
            
            return render_template('dashboard.html', assets=formatted_assets, error=False)
        else:
            flash(f"Error loading assets: {assets}", "error")
            return render_template('dashboard.html', assets=[], error=True)
    except Exception as e:
        flash(f"Error: {str(e)}", "error")
        return render_template('dashboard.html', assets=[], error=True)



@app.route('/add_asset', methods=['GET', 'POST'])
def add_asset():
    """Add new asset"""
    if request.method == 'POST':
        if not blockchain_manager:
            flash("Blockchain connection not available", "error")
            return redirect(url_for('index'))
        
        try:
            asset_id = request.form['asset_id']
            name = request.form['name']
            description = request.form['description']
            location = request.form['location']
            department = request.form['department']
            asset_type = int(request.form['asset_type'])
            purchase_date = int(time.time())  # Current timestamp
            audit_periodicity = int(request.form['audit_periodicity'])
            unit_cost_rupees = float(request.form['unit_cost_rupees']) if request.form['unit_cost_rupees'] else 0
            supplier = request.form['supplier']
            warranty_expiry = request.form['warranty_expiry']
            
            # Add asset to blockchain
            success, message = blockchain_manager.add_asset(
                asset_id, name, description, location, department, asset_type,
                purchase_date, audit_periodicity, unit_cost_rupees, supplier, warranty_expiry
            )
            
            if success:
                # Generate QR code
                qr_success, qr_path = qr_generator.generate_qr_code(asset_id, name)
                if qr_success:
                    flash(f"Asset added successfully! QR code generated.", "success")
                else:
                    flash(f"Asset added but QR code generation failed: {qr_path}", "warning")
            else:
                flash(f"Failed to add asset: {message}", "error")
            
            return redirect(url_for('index'))
        except Exception as e:
            flash(f"Error adding asset: {str(e)}", "error")
            return redirect(url_for('index'))
    
    # Hardcode IT department only
    departments = ['IT']
    
    return render_template('add_asset.html', departments=departments)

@app.route('/scan/<asset_id>')
def scan_asset(asset_id):
    """Scan/View asset details"""
    if not blockchain_manager:
        flash("Blockchain connection not available", "error")
        return redirect(url_for('index'))
    
    try:
        success, asset = blockchain_manager.get_asset(asset_id)
        if success:
            # Format asset data
            formatted_asset = {
                'assetId': asset[0],
                'name': asset[1],
                'description': asset[2],
                'location': asset[3],
                'department': asset[4],
                'assetType': blockchain_manager.get_asset_type_name(asset[5]) if hasattr(blockchain_manager, 'get_asset_type_name') else 'UNKNOWN',
                'purchaseDate': blockchain_manager.format_timestamp(asset[6]) if asset[6] > 0 else 'N/A',
                'lastMaintenance': blockchain_manager.format_timestamp(asset[7]) if asset[7] > 0 else 'Never',
                'lastAudit': blockchain_manager.format_timestamp(asset[8]) if asset[8] > 0 else 'Never',
                'nextAuditDue': blockchain_manager.format_timestamp(asset[9]) if asset[9] > 0 else 'N/A',
                'auditPeriodicity': asset[10],
                'isActive': asset[11],
                'createdAt': blockchain_manager.format_timestamp(asset[12]),
                'unitCostInRupees': asset[13],
                'supplier': asset[14],
                'warrantyExpiry': asset[15]
            }
            
            # Get maintenance logs
            maintenance_success, maintenance_logs = blockchain_manager.get_maintenance_logs(asset_id)
            if maintenance_success:
                formatted_maintenance = []
                for log in maintenance_logs:
                    formatted_maintenance.append({
                        'timestamp': blockchain_manager.format_timestamp(log[0]),
                        'description': log[1],
                        'performedBy': log[2],
                        'cost': log[3],
                        'partsReplaced': log[4] if len(log) > 4 else 'N/A',
                        'nextMaintenanceDue': log[5] if len(log) > 5 else 'N/A'
                    })
            else:
                formatted_maintenance = []
            
            # Get audit logs
            audit_success, audit_logs = blockchain_manager.get_audit_logs(asset_id)
            if audit_success:
                formatted_audit = []
                for log in audit_logs:
                    formatted_audit.append({
                        'timestamp': blockchain_manager.format_timestamp(log[0]),
                        'action': log[1],
                        'performedBy': log[2],
                        'details': log[3],
                        'status': blockchain_manager.get_audit_status_name(log[4]) if hasattr(blockchain_manager, 'get_audit_status_name') else 'UNKNOWN',
                        'locationVerified': log[5] if len(log) > 5 else 'N/A',
                        'itemPresent': log[6] if len(log) > 6 else True,
                        'remarks': log[7] if len(log) > 7 else 'N/A'
                    })
            else:
                formatted_audit = []
            
            return render_template('asset_details.html', 
                                asset=formatted_asset, 
                                maintenance_logs=formatted_maintenance,
                                audit_logs=formatted_audit)
        else:
            flash(f"Asset not found: {asset}", "error")
            return redirect(url_for('index'))
    except Exception as e:
        flash(f"Error loading asset: {str(e)}", "error")
        return redirect(url_for('index'))



@app.route('/log_maintenance', methods=['GET', 'POST'])
def log_maintenance():
    """Log maintenance for an asset"""
    if request.method == 'POST':
        if not blockchain_manager:
            flash("Blockchain connection not available", "error")
            return redirect(url_for('index'))
        
        try:
            asset_id = request.form['asset_id']
            description = request.form['description']
            performed_by = request.form['performed_by']
            cost = int(request.form['cost']) if request.form['cost'] else 0
            parts_replaced = request.form.get('parts_replaced', '')
            next_maintenance_due = request.form.get('next_maintenance_due', '')
            
            success, message = blockchain_manager.log_maintenance(
                asset_id, description, performed_by, cost, parts_replaced, next_maintenance_due
            )
            
            if success:
                flash("Maintenance logged successfully!", "success")
            else:
                flash(f"Failed to log maintenance: {message}", "error")
            
            return redirect(url_for('scan_asset', asset_id=asset_id))
        except Exception as e:
            flash(f"Error logging maintenance: {str(e)}", "error")
            return redirect(url_for('index'))
    
    # Get asset ID from query parameter
    asset_id = request.args.get('asset_id')
    if not asset_id:
        flash("Asset ID required", "error")
        return redirect(url_for('index'))
    
    return render_template('log_maintenance.html', asset_id=asset_id)

@app.route('/conduct_audit', methods=['GET', 'POST'])
def conduct_audit():
    """Conduct an asset audit"""
    if request.method == 'POST':
        if not blockchain_manager:
            flash("Blockchain connection not available", "error")
            return redirect(url_for('index'))
        
        try:
            asset_id = request.form['asset_id']
            performed_by = request.form['performed_by']
            item_present = request.form.get('item_present') == 'true'
            item_condition = request.form['item_condition']
            location_verified = request.form['location_verified']
            remarks = request.form.get('remarks', '')
            
            success, message = blockchain_manager.perform_audit(
                asset_id, performed_by, item_present, location_verified, remarks
            )
            
            if success:
                flash("Audit completed successfully!", "success")
            else:
                flash(f"Failed to complete audit: {message}", "error")
            
            return redirect(url_for('scan_asset', asset_id=asset_id))
        except Exception as e:
            flash(f"Error conducting audit: {str(e)}", "error")
            return redirect(url_for('index'))
    
    # Get asset ID from query parameter
    asset_id = request.args.get('asset_id')
    if not asset_id:
        flash("Asset ID required", "error")
        return redirect(url_for('index'))
    
    # Get asset details for the audit form
    if blockchain_manager:
        success, asset = blockchain_manager.get_asset(asset_id)
        if success:
            asset_data = {
                'assetId': asset[0],
                'name': asset[1],
                'description': asset[2],
                'location': asset[3],
                'department': asset[4]
            }
        else:
            flash("Asset not found", "error")
            return redirect(url_for('index'))
    else:
        flash("Blockchain connection not available", "error")
        return redirect(url_for('index'))
    
    return render_template('conduct_audit.html', asset_id=asset_id, asset=asset_data)

@app.route('/qr_codes/<filename>')
def serve_qr_code(filename):
    """Serve QR code images"""
    return send_from_directory('static/qr_codes', filename)

@app.route('/api/assets')
def api_assets():
    """API endpoint to get all assets"""
    if not blockchain_manager:
        return jsonify({'error': 'Blockchain connection not available'}), 500
    
    try:
        success, assets = blockchain_manager.get_all_assets()
        if success:
            formatted_assets = []
            for asset in assets:
                formatted_assets.append({
                    'assetId': asset[0],
                    'name': asset[1],
                    'description': asset[2],
                    'location': asset[3],
                    'department': asset[4],
                    'assetType': blockchain_manager.get_asset_type_name(asset[5]) if hasattr(blockchain_manager, 'get_asset_type_name') else 'UNKNOWN',
                    'purchaseDate': blockchain_manager.format_timestamp(asset[6]) if asset[6] > 0 else 'N/A',
                    'lastMaintenance': blockchain_manager.format_timestamp(asset[7]) if asset[7] > 0 else 'Never',
                    'lastAudit': blockchain_manager.format_timestamp(asset[8]) if asset[8] > 0 else 'Never',
                    'nextAuditDue': blockchain_manager.format_timestamp(asset[9]) if asset[9] > 0 else 'N/A',
                    'auditPeriodicity': asset[10],
                    'isActive': asset[11],
                    'createdAt': blockchain_manager.format_timestamp(asset[12]),
                    'unitCostInRupees': asset[13],
                    'supplier': asset[14],
                    'warrantyExpiry': asset[15]
                })
            return jsonify(formatted_assets)
        else:
            return jsonify({'error': assets}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/asset/<asset_id>')
def api_asset(asset_id):
    """API endpoint to get specific asset"""
    if not blockchain_manager:
        return jsonify({'error': 'Blockchain connection not available'}), 500
    
    try:
        success, asset = blockchain_manager.get_asset(asset_id)
        if success:
            formatted_asset = {
                'assetId': asset[0],
                'name': asset[1],
                'description': asset[2],
                'location': asset[3],
                'department': asset[4],
                'assetType': blockchain_manager.get_asset_type_name(asset[5]) if hasattr(blockchain_manager, 'get_asset_type_name') else 'UNKNOWN',
                'purchaseDate': blockchain_manager.format_timestamp(asset[6]) if asset[6] > 0 else 'N/A',
                'lastMaintenance': blockchain_manager.format_timestamp(asset[7]) if asset[7] > 0 else 'Never',
                'lastAudit': blockchain_manager.format_timestamp(asset[8]) if asset[8] > 0 else 'Never',
                'nextAuditDue': blockchain_manager.format_timestamp(asset[9]) if asset[9] > 0 else 'N/A',
                'auditPeriodicity': asset[10],
                'isActive': asset[11],
                'createdAt': blockchain_manager.format_timestamp(asset[12]),
                'unitCostInRupees': asset[13],
                'supplier': asset[14],
                'warrantyExpiry': asset[15]
            }
            return jsonify(formatted_asset)
        else:
            return jsonify({'error': asset}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500



if __name__ == '__main__':
    print("🚀 Starting IT Asset Ledger System...")
    print("📋 Make sure Ganache is running on http://127.0.0.1:7545")
    print("🌐 Application will be available at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
