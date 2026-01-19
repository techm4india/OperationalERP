"""
TALLY INTEGRATION SERVICE

Core Principle:
ERP = Operational Truth (WHO did WHAT, WHEN, WHERE, HOW MUCH)
TALLY = Financial Truth (VALUE, GST, Accounts)

ERP NEVER calculates GST
ERP NEVER does accounting logic
ERP generates operational events → Tally records financial vouchers

This service:
- Creates async sync queue entries
- Generates Tally XML payloads
- Handles retry logic
- Never blocks ERP operations
"""

from django.db import transaction
from django.utils import timezone
from .models import TallySyncQueue, TallyEventType, TallySyncStatus
from decimal import Decimal
import xml.etree.ElementTree as ET
import logging

logger = logging.getLogger('erp')


class TallyIntegrationService:
    """
    Tally Integration Service
    
    Async, queue-based integration
    ERP operations never wait for Tally response
    """
    
    @staticmethod
    @transaction.atomic
    def create_sync_entry(event_type, erp_reference_id, reference_number, payload):
        """
        Create Tally sync queue entry
        
        Args:
            event_type: PURCHASE, SALES, STOCK_JOURNAL, PRODUCTION
            erp_reference_id: UUID of ERP record
            reference_number: Human-readable reference (DO-XXX, RMR-XXX)
            payload: Dict with event data
        
        Returns:
            TallySyncQueue: Created sync entry
        """
        sync_entry = TallySyncQueue.objects.create(
            event_type=event_type,
            erp_reference_id=erp_reference_id,
            reference_number=reference_number,
            payload=payload,
            status=TallySyncStatus.PENDING
        )
        
        # Generate XML payload for Tally
        try:
            xml_payload = TallyXMLGenerator.generate_xml(event_type, payload)
            sync_entry.xml_payload = xml_payload
            sync_entry.save()
        except Exception as e:
            logger.error(f"Failed to generate Tally XML for {reference_number}: {str(e)}")
            sync_entry.error_message = f"XML Generation Error: {str(e)}"
            sync_entry.status = TallySyncStatus.FAILED
            sync_entry.save()
        
        logger.info(f"Created Tally sync entry: {reference_number} ({event_type})")
        return sync_entry
    
    @staticmethod
    def process_pending_entries(batch_size=10):
        """
        Process pending Tally sync entries
        Called by Celery task
        
        Args:
            batch_size: Number of entries to process in one batch
        
        Returns:
            dict: Processing statistics
        """
        pending_entries = TallySyncQueue.objects.filter(
            status=TallySyncStatus.PENDING
        ).order_by('created_at')[:batch_size]
        
        stats = {
            'processed': 0,
            'success': 0,
            'failed': 0,
            'errors': []
        }
        
        for entry in pending_entries:
            try:
                # Mark as in progress
                entry.status = TallySyncStatus.IN_PROGRESS
                entry.save()
                
                # Attempt sync (actual Tally connection would be here)
                success = TallyIntegrationService._sync_to_tally(entry)
                
                if success:
                    entry.mark_success(tally_voucher_number=f"TALLY-{entry.reference_number}")
                    stats['success'] += 1
                else:
                    entry.mark_failed("Tally connection failed")
                    stats['failed'] += 1
                
                stats['processed'] += 1
                
            except Exception as e:
                logger.error(f"Error processing sync entry {entry.reference_number}: {str(e)}")
                entry.mark_failed(str(e))
                stats['failed'] += 1
                stats['errors'].append({
                    'reference': entry.reference_number,
                    'error': str(e)
                })
        
        return stats
    
    @staticmethod
    def _sync_to_tally(sync_entry):
        """
        Actual Tally synchronization
        
        OPTIONS:
        1. Tally XML Import (Recommended)
           - Write XML to Tally import folder
           - Tally auto-imports on schedule
        
        2. Tally ODBC
           - Direct database connection
           - Requires Tally ODBC setup
        
        3. Tally HTTP API (if available)
           - REST API to Tally server
        
        For MVP: Simulate success (real implementation would connect to Tally)
        """
        try:
            # SIMULATED: In production, this would:
            # 1. Write XML to Tally import folder, OR
            # 2. Push via ODBC, OR
            # 3. Send to Tally HTTP API
            
            # For MVP demonstration:
            logger.info(f"[SIMULATED] Syncing to Tally: {sync_entry.reference_number}")
            logger.info(f"[SIMULATED] Event Type: {sync_entry.event_type}")
            logger.info(f"[SIMULATED] Payload: {sync_entry.payload}")
            
            # Simulate success (90% success rate for demo)
            import random
            return random.random() > 0.1
            
        except Exception as e:
            logger.error(f"Tally sync failed for {sync_entry.reference_number}: {str(e)}")
            return False
    
    @staticmethod
    def retry_failed_entries():
        """
        Retry failed sync entries
        Called manually or by scheduled task
        """
        failed_entries = TallySyncQueue.objects.filter(
            status=TallySyncStatus.FAILED
        ).filter(
            retry_count__lt=models.F('max_retries')
        )
        
        stats = {
            'retried': 0,
            'success': 0,
            'still_failed': 0
        }
        
        for entry in failed_entries:
            entry.status = TallySyncStatus.PENDING
            entry.save()
            stats['retried'] += 1
        
        # Process the retried entries
        process_stats = TallyIntegrationService.process_pending_entries(
            batch_size=len(failed_entries)
        )
        
        stats.update(process_stats)
        return stats


class TallyXMLGenerator:
    """
    Tally XML Generator
    
    Generates Tally-compatible XML for different voucher types
    
    Reference: Tally XML structure
    https://help.tallysolutions.com/docs/te9rel61/XML_Vouchers.htm
    """
    
    @staticmethod
    def generate_xml(event_type, payload):
        """
        Generate Tally XML based on event type
        
        Args:
            event_type: PURCHASE, SALES, STOCK_JOURNAL, PRODUCTION
            payload: Dict with event data
        
        Returns:
            str: XML string for Tally import
        """
        if event_type == TallyEventType.PURCHASE:
            return TallyXMLGenerator._generate_purchase_xml(payload)
        elif event_type == TallyEventType.SALES:
            return TallyXMLGenerator._generate_sales_xml(payload)
        elif event_type == TallyEventType.STOCK_JOURNAL:
            return TallyXMLGenerator._generate_stock_journal_xml(payload)
        elif event_type == TallyEventType.PRODUCTION:
            return TallyXMLGenerator._generate_production_xml(payload)
        else:
            raise ValueError(f"Unknown event type: {event_type}")
    
    @staticmethod
    def _generate_purchase_xml(payload):
        """
        Generate Purchase Voucher XML
        
        Used for: Raw Material Receipt
        
        payload structure:
        {
            'receipt_number': 'RMR-XXX',
            'supplier_name': 'ABC Suppliers',
            'receipt_date': '2026-01-18',
            'items': [
                {
                    'product_name': 'Fresh Baby Corn',
                    'quantity': 500,
                    'unit': 'kg',
                    'rate': 50,
                    'godown': 'Cold Storage A'
                }
            ]
        }
        """
        envelope = ET.Element('ENVELOPE')
        header = ET.SubElement(envelope, 'HEADER')
        ET.SubElement(header, 'TALLYREQUEST').text = 'Import Data'
        
        body = ET.SubElement(envelope, 'BODY')
        import_data = ET.SubElement(body, 'IMPORTDATA')
        request_desc = ET.SubElement(import_data, 'REQUESTDESC')
        ET.SubElement(request_desc, 'REPORTNAME').text = 'Vouchers'
        
        request_data = ET.SubElement(import_data, 'REQUESTDATA')
        voucher = ET.SubElement(request_data, 'TALLYMESSAGE', {'xmlns:UDF': 'TallyUDF'})
        
        # Voucher details
        voucher_elem = ET.SubElement(voucher, 'VOUCHER', {
            'REMOTEID': payload.get('receipt_number', ''),
            'VCHTYPE': 'Purchase',
            'ACTION': 'Create'
        })
        
        ET.SubElement(voucher_elem, 'DATE').text = payload.get('receipt_date', '')
        ET.SubElement(voucher_elem, 'VOUCHERTYPENAME').text = 'Purchase'
        ET.SubElement(voucher_elem, 'VOUCHERNUMBER').text = payload.get('receipt_number', '')
        ET.SubElement(voucher_elem, 'PARTYLEDGERNAME').text = payload.get('supplier_name', '')
        ET.SubElement(voucher_elem, 'NARRATION').text = f"ERP Receipt: {payload.get('receipt_number', '')}"
        
        # Inventory allocations
        all_ledger_entries = ET.SubElement(voucher_elem, 'ALLLEDGERENTRIES.LIST')
        
        for item in payload.get('items', []):
            ledger = ET.SubElement(all_ledger_entries, 'LEDGER')
            ET.SubElement(ledger, 'STOCKITEMNAME').text = item.get('product_name', '')
            ET.SubElement(ledger, 'ISDEEMEDPOSITIVE').text = 'Yes'
            
            # Inventory allocation
            inv_alloc = ET.SubElement(ledger, 'INVENTORYALLOCATIONS.LIST')
            ET.SubElement(inv_alloc, 'STOCKITEMNAME').text = item.get('product_name', '')
            ET.SubElement(inv_alloc, 'ACTUALQTY').text = f"{item.get('quantity', 0)} {item.get('unit', '')}"
            ET.SubElement(inv_alloc, 'RATE').text = str(item.get('rate', 0))
            ET.SubElement(inv_alloc, 'GODOWNNAME').text = item.get('godown', '')
        
        # Convert to string
        return ET.tostring(envelope, encoding='unicode')
    
    @staticmethod
    def _generate_sales_xml(payload):
        """
        Generate Sales Voucher XML
        
        Used for: Dispatch Order
        
        payload structure:
        {
            'dispatch_number': 'DO-XXX',
            'customer_name': 'XYZ Dealer',
            'dispatch_date': '2026-01-18',
            'items': [
                {
                    'product_name': 'Frozen Baby Corn 500g',
                    'batch_number': 'FG-20260118-XXX',
                    'quantity': 100,
                    'unit': 'packet',
                    'rate': 80,
                    'godown': 'Cold Storage A'
                }
            ]
        }
        """
        envelope = ET.Element('ENVELOPE')
        header = ET.SubElement(envelope, 'HEADER')
        ET.SubElement(header, 'TALLYREQUEST').text = 'Import Data'
        
        body = ET.SubElement(envelope, 'BODY')
        import_data = ET.SubElement(body, 'IMPORTDATA')
        request_desc = ET.SubElement(import_data, 'REQUESTDESC')
        ET.SubElement(request_desc, 'REPORTNAME').text = 'Vouchers'
        
        request_data = ET.SubElement(import_data, 'REQUESTDATA')
        voucher = ET.SubElement(request_data, 'TALLYMESSAGE', {'xmlns:UDF': 'TallyUDF'})
        
        # Voucher details
        voucher_elem = ET.SubElement(voucher, 'VOUCHER', {
            'REMOTEID': payload.get('dispatch_number', ''),
            'VCHTYPE': 'Sales',
            'ACTION': 'Create'
        })
        
        ET.SubElement(voucher_elem, 'DATE').text = payload.get('dispatch_date', '')
        ET.SubElement(voucher_elem, 'VOUCHERTYPENAME').text = 'Sales'
        ET.SubElement(voucher_elem, 'VOUCHERNUMBER').text = payload.get('dispatch_number', '')
        ET.SubElement(voucher_elem, 'PARTYLEDGERNAME').text = payload.get('customer_name', '')
        ET.SubElement(voucher_elem, 'NARRATION').text = f"ERP Dispatch: {payload.get('dispatch_number', '')}"
        
        # Inventory allocations
        all_ledger_entries = ET.SubElement(voucher_elem, 'ALLLEDGERENTRIES.LIST')
        
        for item in payload.get('items', []):
            ledger = ET.SubElement(all_ledger_entries, 'LEDGER')
            ET.SubElement(ledger, 'STOCKITEMNAME').text = item.get('product_name', '')
            ET.SubElement(ledger, 'ISDEEMEDPOSITIVE').text = 'No'  # Outward for sales
            
            # Inventory allocation with batch
            inv_alloc = ET.SubElement(ledger, 'INVENTORYALLOCATIONS.LIST')
            ET.SubElement(inv_alloc, 'STOCKITEMNAME').text = item.get('product_name', '')
            ET.SubElement(inv_alloc, 'ACTUALQTY').text = f"-{item.get('quantity', 0)} {item.get('unit', '')}"
            ET.SubElement(inv_alloc, 'RATE').text = str(item.get('rate', 0))
            ET.SubElement(inv_alloc, 'GODOWNNAME').text = item.get('godown', '')
            ET.SubElement(inv_alloc, 'BATCHNAME').text = item.get('batch_number', '')
        
        return ET.tostring(envelope, encoding='unicode')
    
    @staticmethod
    def _generate_stock_journal_xml(payload):
        """
        Generate Stock Journal XML
        
        Used for: Stock adjustments, transfers
        """
        # Simplified stock journal structure
        envelope = ET.Element('ENVELOPE')
        header = ET.SubElement(envelope, 'HEADER')
        ET.SubElement(header, 'TALLYREQUEST').text = 'Import Data'
        
        body = ET.SubElement(envelope, 'BODY')
        ET.SubElement(body, 'DESC').text = 'Stock Journal from ERP'
        
        return ET.tostring(envelope, encoding='unicode')
    
    @staticmethod
    def _generate_production_xml(payload):
        """
        Generate Production Journal XML
        
        Used for: Manufacturing entries (optional)
        Note: Production is internal operation, may not need Tally entry
        """
        # Production is typically internal - may not sync to Tally
        # Only final stock adjustments matter
        envelope = ET.Element('ENVELOPE')
        ET.SubElement(envelope, 'NOTE').text = 'Production entry - internal operation'
        return ET.tostring(envelope, encoding='unicode')


class FEFODispatchHelper:
    """
    FEFO (First Expiry First Out) Helper
    
    For frozen food, always dispatch batches expiring soonest first
    Critical for food safety and regulatory compliance
    """
    
    @staticmethod
    def suggest_batches_for_dispatch(product, required_quantity):
        """
        Suggest batches for dispatch using FEFO logic
        
        Args:
            product: Product to dispatch
            required_quantity: Quantity needed
        
        Returns:
            list: List of (batch, quantity) tuples
        """
        from production.models import FinishedGoodsBatch, QCStatus
        
        # Get all available batches ordered by expiry date (FEFO)
        available_batches = FinishedGoodsBatch.objects.filter(
            product=product,
            qc_status=QCStatus.PASS,
            available_quantity__gt=0,
            is_deleted=False
        ).order_by('expiry_date')  # FEFO: First Expiry First Out
        
        suggestions = []
        remaining_quantity = required_quantity
        
        for batch in available_batches:
            if remaining_quantity <= 0:
                break
            
            # Check if batch is expired
            if batch.expiry_date < timezone.now().date():
                continue  # Skip expired batches
            
            # Take what's available from this batch
            quantity_from_batch = min(remaining_quantity, batch.available_quantity)
            
            suggestions.append({
                'batch': batch,
                'batch_number': batch.batch_number,
                'expiry_date': batch.expiry_date,
                'available_quantity': batch.available_quantity,
                'suggested_quantity': quantity_from_batch,
                'days_to_expiry': (batch.expiry_date - timezone.now().date()).days
            })
            
            remaining_quantity -= quantity_from_batch
        
        if remaining_quantity > 0:
            # Insufficient stock
            return {
                'success': False,
                'reason': f'Insufficient stock. Required: {required_quantity}, Available: {required_quantity - remaining_quantity}',
                'suggestions': suggestions
            }
        
        return {
            'success': True,
            'suggestions': suggestions
        }
