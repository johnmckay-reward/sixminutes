class Sixminutes < Formula
  desc "Collection of terminal-based visual demos and games"
  homepage "https://github.com/YOURUSERNAME/sixminutes"
  url "https://github.com/YOURUSERNAME/sixminutes/archive/refs/tags/v1.0.0.tar.gz"
  sha256 "REPLACE_WITH_ACTUAL_SHA256"
  license "MIT"

  depends_on "python@3.11"

  def install
    # Install all Python files to libexec
    libexec.install Dir["*.py"]

    # Create wrapper script
    (bin/"sixminutes").write <<~EOS
      #!/bin/bash
      cd "#{libexec}" && exec python3 menu.py "$@"
    EOS

    # Create individual demo launchers
    %w[fireworks donut fluid matrix mandelbrot snake waves plasma life stars tunnel bouncing].each do |demo|
      (bin/"sixminutes-#{demo}").write <<~EOS
        #!/bin/bash
        cd "#{libexec}" && exec python3 #{demo}.py "$@"
      EOS
    end
  end

  test do
    assert_predicate bin/"sixminutes", :executable?
  end
end
