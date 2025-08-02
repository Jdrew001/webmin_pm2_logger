#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;
use JSON;

&init_config();

# Set content type for JSON response with proper headers
print "Content-Type: application/json; charset=UTF-8\n";
print "Cache-Control: no-cache, no-store, must-revalidate\n";
print "Pragma: no-cache\n";
print "Expires: 0\n";
print "\n";

# Get PM2 process list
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
        print encode_json({error => "Error parsing PM2 data: $@"});
        exit;
    }
}

# Calculate stats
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

# Format process data for table
my @process_data = ();
foreach my $proc (@processes) {
    my $pm_id = $proc->{pm_id} // 'N/A';
    my $name = $proc->{name} // 'Unknown';
    my $status = $proc->{pm2_env}->{status} // 'unknown';
    my $cpu = $proc->{monit}->{cpu} // 0;
    my $memory = $proc->{monit}->{memory} // 0;
    my $uptime = $proc->{pm2_env}->{pm_uptime} // 0;
    my $restarts = $proc->{pm2_env}->{restart_time} // 0;
    
    # Format memory
    my $memory_mb = sprintf("%.1f", $memory / 1024 / 1024);
    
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
    
    push @process_data, {
        id => $pm_id,
        name => $name,
        status => $status,
        cpu => $cpu,
        memory => $memory_mb,
        uptime => $uptime_str,
        restarts => $restarts
    };
}

# Return JSON response
my $response = {
    stats => {
        total_processes => $total_processes,
        running_processes => $running_processes,
        stopped_processes => $stopped_processes,
        total_cpu => sprintf("%.1f", $total_cpu),
        total_memory => sprintf("%.1f", $total_memory / 1024 / 1024),
        total_restarts => $total_restarts
    },
    processes => \@process_data,
    timestamp => time()
};

print encode_json($response);
