#!/usr/bin/python3
# -*- coding: utf-8 -*-

import json
from pathlib import Path

import click
import coloredlogs
from libs.decorator import withlog
from libs.CommandGenerator import CommandGenerator
from libs.typst import write_typst


@click.group()
@click.option('-l', '--level', type=click.Choice(['CRITICAL', 'ERROR', 'WARNING', 'INFO', 'DEBUG']), help='log level',
              default='INFO')
def cli(level: str):
    coloredlogs.install(milliseconds=True,
                        level=level,
                        fmt='%(asctime)s:%(msecs)03d %(levelname)s %(programname)s::%(name)s [%(process)d] %(message)s',
                        field_styles={'asctime': {'color': 'green'},
                                      'msecs': {'color': 'green'},
                                      'hostname': {'color': 'red'},
                                      'levelname': {'bold': True, 'color': 'magenta'},
                                      'name': {'faint': True, 'color': 'blue'},
                                      'programname': {'bold': True, 'color': 'cyan'},
                                      'process': {'faint': True, 'color': 'green'},
                                      'username': {'color': 'yellow'}},
                        level_styles={'critical': {'bold': True, 'color': 'red'},
                                      'debug': {'color': 'cyan'},
                                      'error': {'color': 'red'},
                                      'info': {'bright': True, 'color': 'white'},
                                      'notice': {'color': 'magenta'},
                                      'spam': {'color': 'green', 'faint': True},
                                      'success': {'bold': True, 'color': 'green'},
                                      'verbose': {'color': 'blue'},
                                      'warning': {'bright': True, 'color': 'yellow'}})


@cli.command('gen')
@click.option('--format', 'output_format', type=click.Choice(['tex', 'typst']), default='tex', show_default=True)
@click.option('-o', '--out', type=click.Path(exists=True, file_okay=False, path_type=Path),
              help='Output folder, defaults to the selected format.')
@click.argument('data', default='data/detail', type=click.Path(exists=True, file_okay=False, path_type=Path))
def _gen_commands(output_format, out, data):
    """Generate LaTeX commands or Typst documents and sequence data."""

    @withlog
    def gen_commands(_out_folder: Path, _data_folder: Path, **kwargs):
        commands = []
        for path in _data_folder.rglob('*.json'):
            if path.is_file():
                with path.open(encoding='utf-8-sig') as source:
                    commands.append(CommandGenerator(path.stem, json.load(source)))

        commands.sort()
        if output_format == 'typst':
            write_typst(_out_folder, commands)
            return
        with click.open_file(_out_folder / 'oeis.tex', 'w', encoding='utf-8', atomic=True) as output:
            output.writelines(command.str_tex() + '\n\n' for command in commands)

    gen_commands(out or Path(output_format), data)


if __name__ == '__main__':
    cli()
