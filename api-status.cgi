#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;

&init_config();

# Set content type with proper headers
print "Content-Type: text/plain; charset=UTF-8\n";
print "Cache-Control: no-cache, no-store, must-revalidate\n";
print "Pragma: no-cache\n";
print "Expires: 0\n";
print "\n";

# Get raw PM2 status
my @status_lines = `pm2 status --no-color 2>/dev/null`;
my $status_output = join("", @status_lines);

print $status_output || "PM2 not found or no processes running.";
