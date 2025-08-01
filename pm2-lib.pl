#!/usr/bin/perl
# pm2-lib.pl
# Common functions for PM2 management

BEGIN { push(@INC, ".."); };
use WebminCore;
&init_config();

# Check if PM2 is installed and accessible
sub check_pm2
{
    my $pm2_version = `pm2 --version 2>/dev/null`;
    return $pm2_version ? 1 : 0;
}

# Get PM2 process list as JSON
sub get_pm2_processes
{
    my $json_output = `pm2 jlist 2>/dev/null`;
    return $json_output;
}

# Format uptime from milliseconds
sub format_uptime
{
    my ($uptime_ms) = @_;
    return "N/A" unless $uptime_ms > 0;
    
    my $uptime_seconds = (time() * 1000 - $uptime_ms) / 1000;
    
    if ($uptime_seconds > 86400) {
        return sprintf("%.1fd", $uptime_seconds / 86400);
    } elsif ($uptime_seconds > 3600) {
        return sprintf("%.1fh", $uptime_seconds / 3600);
    } elsif ($uptime_seconds > 60) {
        return sprintf("%.1fm", $uptime_seconds / 60);
    } else {
        return sprintf("%.0fs", $uptime_seconds);
    }
}

# Format memory usage
sub format_memory
{
    my ($memory_bytes) = @_;
    return "0 MB" unless $memory_bytes > 0;
    
    if ($memory_bytes > 1024 * 1024 * 1024) {
        return sprintf("%.1f GB", $memory_bytes / (1024 * 1024 * 1024));
    } else {
        return sprintf("%.1f MB", $memory_bytes / (1024 * 1024));
    }
}

# Execute PM2 command safely
sub execute_pm2_command
{
    my ($command) = @_;
    my $output = `pm2 $command 2>&1`;
    my $exit_code = $? >> 8;
    return ($output, $exit_code);
}

1;
