#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;
use Fcntl qw(F_GETFL F_SETFL O_NONBLOCK);

&init_config();

# Get parameters from query string
my $query = $ENV{'QUERY_STRING'} || '';
my %params = ();
foreach my $pair (split('&', $query)) {
    my ($key, $value) = split('=', $pair, 2);
    $key =~ s/%([0-9A-Fa-f]{2})/chr(hex($1))/eg if $key;
    $value =~ s/%([0-9A-Fa-f]{2})/chr(hex($1))/eg if $value;
    $params{$key} = $value if $key;
}

my $id = $params{'id'} || '';
my $name = $params{'name'} || '';
my $lines = $params{'lines'} || '100';

my $log_output = "";

# Check if this is a streaming request
my $streaming = $params{'streaming'} || $params{'stream'} || '';

if ($streaming eq 'true') {
    # For streaming mode, use real tail -f for live streaming
    print "Content-Type: text/event-stream\n";
    print "Cache-Control: no-cache\n";
    print "Connection: keep-alive\n";
    print "X-Accel-Buffering: no\n";  # Disable nginx buffering
    print "\n";
    
    # Find the log files
    my @potential_patterns = ();
    my @log_files = ();
    
    if ($id eq 'all') {
        # For all logs, find only PM2 output log files (not error logs)
        my @all_logs = `find ~/.pm2/logs -name "*-out-*.log" 2>/dev/null | head -5`;
        chomp(@all_logs);
        @log_files = @all_logs;
    } else {
        push @potential_patterns, $name if $name;
        push @potential_patterns, $id if $id && $id ne $name;
        
        foreach my $pattern (@potential_patterns) {
            # Only look for output logs, not error logs
            my @out_logs = `find ~/.pm2/logs -name "${pattern}-out-*.log" 2>/dev/null`;
            chomp(@out_logs);
            
            if (@out_logs) {
                @log_files = @out_logs;
                last;
            }
        }
        
        # If no specific pattern found, try broader search for output logs only
        if (!@log_files && $name) {
            my @fallback_logs = `find ~/.pm2/logs -name "*${name}*-out-*.log" 2>/dev/null`;
            chomp(@fallback_logs);
            @log_files = @fallback_logs if @fallback_logs;
        }
    }
    
    if (@log_files) {
        # Send initial connection message
        print "data: === REAL-TIME LOG STREAM CONNECTED ===\n\n";
        STDOUT->flush();
        
        # Show last 10 lines first
        my $files = join(' ', map { "\"$_\"" } @log_files);
        my $initial_content = `tail -n 10 $files 2>/dev/null`;
        
        if ($initial_content) {
            # Split into lines and send each as a separate event
            my @lines = split(/\n/, $initial_content);
            foreach my $line (@lines) {
                chomp($line);
                # Format for EventSource - escape special characters
                $line =~ s/\r//g;  # Remove carriage returns
                $line =~ s/\n//g;  # Remove any remaining newlines
                $line =~ s/\t/    /g;  # Convert tabs to spaces
                print "data: $line\n\n";
                STDOUT->flush();
            }
        }
        
        print "data: === NOW STREAMING LIVE ===\n\n";
        STDOUT->flush();
        
        # Now start real streaming with tail -f
        # Use tail -f with --retry to handle file rotation
        my $tail_cmd = "tail -f --retry " . join(' ', map { "\"$_\"" } @log_files) . " 2>/dev/null";
        
        # Open the tail command as a pipe for continuous reading
        if (open(my $tail_pipe, '-|', $tail_cmd)) {
            # Set the pipe to non-blocking mode
            my $flags = fcntl($tail_pipe, F_GETFL, 0) or die "Can't get flags: $!";
            fcntl($tail_pipe, F_SETFL, $flags | O_NONBLOCK) or die "Can't set non-blocking: $!";
            
            # Stream the output in real-time
            while (1) {
                my $line = <$tail_pipe>;
                if (defined $line) {
                    chomp($line);
                    # Format for EventSource
                    $line =~ s/\r//g;  # Remove carriage returns
                    $line =~ s/\n//g;  # Remove any remaining newlines
                    $line =~ s/\t/    /g;  # Convert tabs to spaces
                    
                    # Send the line immediately
                    print "data: $line\n\n";
                    STDOUT->flush();
                } else {
                    # No data available, sleep briefly to prevent busy waiting
                    select(undef, undef, undef, 0.1);  # Sleep 0.1 seconds
                }
            }
            
            close($tail_pipe);
        } else {
            print "data: Error: Could not start real-time log streaming\n\n";
            STDOUT->flush();
        }
    } else {
        print "data: No log files found for streaming\n\n";
        STDOUT->flush();
    }
    exit;
}

# For non-streaming requests, use tail -n for recent lines
my $recent_lines = $lines > 50 ? 50 : ($lines > 10 ? $lines : 10);

if ($id eq 'all') {
    # Get recent logs from all PM2 processes using direct file access
    my @all_out_logs = `find ~/.pm2/logs -name "*-out*.log" 2>/dev/null`;
    my @all_err_logs = `find ~/.pm2/logs -name "*-error*.log" 2>/dev/null`;
    
    chomp(@all_out_logs);
    chomp(@all_err_logs);
    
    # Process output logs
    foreach my $out_log (@all_out_logs) {
        if (-f $out_log) {
            my $recent_out = `tail -n $recent_lines "$out_log" 2>/dev/null`;
            if ($recent_out && length($recent_out) > 5) {
                my $filename = $out_log;
                $filename =~ s/.*\///; # Get just the filename
                $log_output .= "=== OUTPUT ($filename) ===\n" . $recent_out . "\n";
            }
        }
    }
    
    # Process error logs
    foreach my $err_log (@all_err_logs) {
        if (-f $err_log) {
            my $recent_err = `tail -n 5 "$err_log" 2>/dev/null`; # Fewer error lines
            if ($recent_err && length($recent_err) > 5) {
                my $filename = $err_log;
                $filename =~ s/.*\///; # Get just the filename
                $log_output .= "=== ERROR ($filename) ===\n" . $recent_err . "\n";
            }
        }
    }
} else {
    # Get logs for specific process using direct file access with tail
    my @potential_patterns = ();
    push @potential_patterns, $name if $name;
    push @potential_patterns, $id if $id && $id ne $name;
    
    foreach my $pattern (@potential_patterns) {
        # Look for log files using flexible patterns to match PM2's naming conventions
        my @out_logs = `find ~/.pm2/logs -name "${pattern}-out*.log" 2>/dev/null`;
        my @err_logs = `find ~/.pm2/logs -name "${pattern}-error*.log" 2>/dev/null`;
        
        chomp(@out_logs);
        chomp(@err_logs);
        
        # Process all matching output logs with tail -n
        foreach my $out_log (@out_logs) {
            if (-f $out_log) {
                my $recent_out = `tail -n $recent_lines "$out_log" 2>/dev/null`;
                if ($recent_out && length($recent_out) > 5) {
                    my $filename = $out_log;
                    $filename =~ s/.*\///; # Get just the filename
                    $log_output .= "=== OUTPUT ($filename) ===\n" . $recent_out . "\n";
                }
            }
        }
        
        # Process all matching error logs with tail -n
        foreach my $err_log (@err_logs) {
            if (-f $err_log) {
                my $recent_err = `tail -n 10 "$err_log" 2>/dev/null`; # Show some error context
                if ($recent_err && length($recent_err) > 5) {
                    my $filename = $err_log;
                    $filename =~ s/.*\///; # Get just the filename
                    $log_output .= "=== ERROR ($filename) ===\n" . $recent_err . "\n";
                }
            }
        }
        
        last if $log_output && length($log_output) > 20; # Stop after first successful match
    }
}

# Ensure we always return something meaningful
if (!$log_output || length($log_output) < 5) {
    $log_output = "[No recent log activity found]\n\nPossible reasons:\n1. The process is idle (no new requests/activity)\n2. The process may have just started\n3. Log files may not exist yet\n4. Logs may be written to a different location\n\nTry making a request to your application to generate some logs.";
} elsif ($log_output =~ /^\s*$/s) {
    $log_output = "[Log files are empty - no recent activity]";
}

# Add timestamp to help with real-time monitoring
my $current_time = scalar localtime();
$log_output = "=== LIVE LOG TAIL ===\nFetched at: $current_time\nShowing last $recent_lines lines from log files\n\n" . $log_output;

# Clean up the output and ensure it's valid UTF-8
$log_output =~ s/\r\n/\n/g;  # Normalize line endings
$log_output =~ s/\r/\n/g;    # Convert remaining CR to LF

# Set headers for non-streaming requests
print "Content-Type: text/plain; charset=UTF-8\n";
print "Cache-Control: no-cache, no-store, must-revalidate\n";
print "Pragma: no-cache\n";
print "Expires: 0\n";
print "X-Accel-Buffering: no\n";  # Disable nginx buffering
print "\n";

print $log_output;
