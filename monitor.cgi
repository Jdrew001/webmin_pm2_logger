#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;
use JSON;

&init_config();

&ui_print_header(undef, "PM2 System Monitor", "", undef, 1, 1);

# Add the same styling as index.cgi
print <<'EOF';
<style>
.pm2-container {
    max-width: 1200px;
    margin: 0 auto;
}

.pm2-actions {
    display: inline-flex;
    gap: 8px;
    flex-wrap: wrap;
}

.pm2-btn {
    padding: 4px 8px;
    font-size: 12px;
    border: 1px solid #ddd;
    border-radius: 4px;
    background: #f8f9fa;
    color: #333;
    text-decoration: none;
    cursor: pointer;
    transition: all 0.2s;
}

.pm2-btn:hover {
    background: #e9ecef;
    text-decoration: none;
}

.pm2-btn.btn-primary {
    background: #007bff;
    border-color: #007bff;
    color: white;
}

.pm2-btn.btn-primary:hover {
    background: #0056b3;
    border-color: #0056b3;
}

.pm2-btn.btn-info {
    background: #17a2b8;
    border-color: #17a2b8;
    color: white;
}

.pm2-btn.btn-info:hover {
    background: #138496;
    border-color: #138496;
}

.pm2-btn.btn-success {
    background: #28a745;
    border-color: #28a745;
    color: white;
}

.pm2-btn.btn-success:hover {
    background: #1e7e34;
    border-color: #1e7e34;
}

.pm2-container table {
    width: 100%;
    border-collapse: collapse;
    margin: 16px 0;
}

.pm2-container table th {
    background-color: #343a40;
    color: #ffffff;
    padding: 12px 8px;
    text-align: left;
    border-bottom: 2px solid #dee2e6;
    font-weight: bold;
}

.pm2-container table td {
    padding: 8px;
    text-align: left;
    border-bottom: 1px solid #dee2e6;
    vertical-align: middle;
}

.pm2-container table tbody tr:hover {
    background-color: #f8f9fa;
    transition: background-color 0.2s;
}

.status-indicator {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-right: 6px;
}

.status-online { background-color: #28a745; }
.status-stopped { background-color: #dc3545; }
.status-error { background-color: #fd7e14; }
</style>

<script>
let autoRefreshInterval = null;
let autoRefreshEnabled = false;

function refreshData() {
    fetch(window.location.href)
        .then(response => response.text())
        .then(data => {
            const parser = new DOMParser();
            const doc = parser.parseFromString(data, 'text/html');
            const newTable = doc.querySelector('table');
            const currentTable = document.querySelector('table');
            
            if (newTable && currentTable) {
                currentTable.parentNode.replaceChild(newTable, currentTable);
            }
        })
        .catch(error => {
            console.error('Error refreshing data:', error);
        });
}

function toggleAutoRefresh() {
    const btn = document.getElementById('autoRefreshBtn');
    
    if (autoRefreshEnabled) {
        clearInterval(autoRefreshInterval);
        autoRefreshInterval = null;
        autoRefreshEnabled = false;
        btn.textContent = '⏰ Auto-refresh: OFF';
        btn.className = 'pm2-btn btn-info';
    } else {
        autoRefreshInterval = setInterval(refreshData, 3000);
        autoRefreshEnabled = true;
        btn.textContent = '⏰ Auto-refresh: ON';
        btn.className = 'pm2-btn btn-success';
    }
}
</script>

<div class="pm2-container">
EOF

# Navigation with proper styling
print '<div class="pm2-actions" style="margin-bottom: 20px;">';
print '<a href="index.cgi" class="pm2-btn btn-primary">← Process Manager</a>';
print '<a href="logs.cgi?id=all&name=all" class="pm2-btn btn-info">📄 All Logs</a>';
print '<button class="pm2-btn btn-primary" onclick="refreshData()">🔄 Refresh</button>';
print '<button class="pm2-btn btn-info" onclick="toggleAutoRefresh()" id="autoRefreshBtn">⏰ Auto-refresh: OFF</button>';
print '</div>';

# Get PM2 process data
my $pm2_list_json = `pm2 jlist 2>/dev/null`;
my @processes = ();
my $total_processes = 0;
my $running_processes = 0;
my $stopped_processes = 0;
my $total_cpu = 0;
my $total_memory = 0;
my $total_restarts = 0;

if ($pm2_list_json) {
    eval {
        @processes = @{decode_json($pm2_list_json)};
    };
    if ($@) {
        print "<div class='card'><div style='color: red;'>Error parsing PM2 data: $@</div></div>";
    }
}

# Calculate totals
foreach my $proc (@processes) {
    $total_processes++;
    my $status = $proc->{pm2_env}->{status} // 'unknown';
    if ($status eq 'online') {
        $running_processes++;
    } else {
        $stopped_processes++;
    }
    $total_cpu += $proc->{monit}->{cpu} // 0;
    $total_memory += $proc->{monit}->{memory} // 0;
    $total_restarts += $proc->{pm2_env}->{restart_time} // 0;
}

# Display system metrics
print &ui_subheading("System Overview");

print &ui_table_start("System Metrics", "width=100%", 6);
print &ui_table_row("Total Processes:", "<b>$total_processes</b>");
print &ui_table_row("Running:", "<b style='color: #28a745;'>$running_processes</b>");
print &ui_table_row("Stopped:", "<b style='color: #dc3545;'>$stopped_processes</b>");
print &ui_table_row("Total CPU:", "<b>" . sprintf("%.1f%%", $total_cpu) . "</b>");
print &ui_table_row("Total Memory:", "<b>" . sprintf("%.1f MB", $total_memory / 1024 / 1024) . "</b>");
print &ui_table_row("Total Restarts:", "<b>$total_restarts</b>");
print &ui_table_end();

# Display individual processes
if (@processes) {
    print &ui_subheading("Process Details");
    
    # Create table for processes
    my @headers = ("Name (ID)", "Status", "PID", "CPU", "Memory", "Uptime", "Restarts", "Actions");
    my @table_data = ();
    
    foreach my $proc (@processes) {
        my $pm_id = $proc->{pm_id} // 'N/A';
        my $name = $proc->{name} // 'Unknown';
        my $status = $proc->{pm2_env}->{status} // 'unknown';
        my $cpu = $proc->{monit}->{cpu} // 0;
        my $memory = $proc->{monit}->{memory} // 0;
        my $uptime = $proc->{pm2_env}->{pm_uptime} // 0;
        my $restarts = $proc->{pm2_env}->{restart_time} // 0;
        my $pid = $proc->{pid} // 'N/A';
        
        # Format uptime
        my $uptime_str = "N/A";
        if ($uptime > 0) {
            my $uptime_seconds = (time() * 1000 - $uptime) / 1000;
            if ($uptime_seconds > 86400) {
                $uptime_str = sprintf("%.1fd", $uptime_seconds / 86400);
            } elsif ($uptime_seconds > 3600) {
                $uptime_str = sprintf("%.1fh", $uptime_seconds / 3600);
            } elsif ($uptime_seconds > 60) {
                $uptime_str = sprintf("%.1fm", $uptime_seconds / 60);
            } else {
                $uptime_str = sprintf("%.0fs", $uptime_seconds);
            }
        }
        
        # Format status with color
        my $status_display = $status;
        if ($status eq 'online') {
            $status_display = "<span style='color: #28a745; font-weight: bold;'>$status</span>";
        } elsif ($status eq 'stopped') {
            $status_display = "<span style='color: #dc3545; font-weight: bold;'>$status</span>";
        } elsif ($status eq 'error' || $status eq 'errored') {
            $status_display = "<span style='color: #fd7e14; font-weight: bold;'>$status</span>";
        }
        
        # Create action links
        my $actions = "";
        $actions .= "<a href='action.cgi?action=restart&id=$pm_id'>Restart</a> | ";
        $actions .= "<a href='logs.cgi?id=$pm_id&name=$name'>Logs</a>";
        if ($status eq 'online') {
            $actions .= " | <a href='action.cgi?action=stop&id=$pm_id'>Stop</a>";
        }
        
        # Add to table data
        push @table_data, [
            "$name (#$pm_id)",
            $status_display,
            $pid,
            "${cpu}%",
            sprintf("%.1f MB", $memory / 1024 / 1024),
            $uptime_str,
            $restarts,
            $actions
        ];
    }
    
    print &ui_columns_table(\@headers, undef, \@table_data, undef, 0, undef, undef, undef);
} else {
    print &ui_subheading("No PM2 processes found");
    print "<p>Either PM2 is not installed or no processes are running.</p>";
}

print '</div>'; # Close pm2-container

&ui_print_footer("", "Return to module index");
