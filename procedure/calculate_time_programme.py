from flask_login import current_user
from sqlalchemy import and_
import math
import random

from app import db
import models.programme_learning_models as prog_mod
import models.instruction_models as inst_mod


def auto_calculate_time_instruction():

    select_programme = prog_mod.ProgrammeLearning.query. \
        filter(prog_mod.ProgrammeLearning.access_status == current_user.access_user). \
        order_by(prog_mod.ProgrammeLearning.id_type_programme.asc()). \
        order_by(prog_mod.ProgrammeLearning.index_programme.asc()). \
        all()

    for item_prog in select_programme:

        select_theme_in_programme = prog_mod.ThemeInProgramme.query.\
            filter(prog_mod.ThemeInProgramme.id_programme_learning == item_prog.id).\
            all()
        for item_theme in select_theme_in_programme:
            if item_theme.time_in_theme:
                fixed_minute_in_theme = 0

                select_instruction_in_theme = prog_mod.TimeInstructionInTheme.query. \
                    filter(and_(prog_mod.TimeInstructionInTheme.id_theme_in_programme == item_theme.id,
                                prog_mod.TimeInstructionInTheme.change_time == False)). \
                    all()
                for item_no_change in select_instruction_in_theme:
                    fixed_minute_in_theme += item_no_change.time_in_lesson

                free_minute = item_theme.time_in_theme * 60 - fixed_minute_in_theme

                select_instruction_in_theme = prog_mod.TimeInstructionInTheme.query. \
                    filter(and_(prog_mod.TimeInstructionInTheme.id_theme_in_programme == item_theme.id,
                                prog_mod.TimeInstructionInTheme.change_time)). \
                    all()
                count_instruction_in_theme = prog_mod.TimeInstructionInTheme.query. \
                    filter(and_(prog_mod.TimeInstructionInTheme.id_theme_in_programme == item_theme.id,
                                prog_mod.TimeInstructionInTheme.change_time)). \
                    count()

                if count_instruction_in_theme > 0:
                    min_minute = math.floor((free_minute / count_instruction_in_theme) / 2) * 2
                    delta_minute = math.floor((min_minute * 0.1) / 2) * 2

                    for item_instruction in select_instruction_in_theme:

                        if count_instruction_in_theme > 1:
                            boo = False if random.getrandbits(1) == 0 else True
                            min_minute = math.floor((free_minute / count_instruction_in_theme) / 2) * 2
                            item_minute = min_minute + delta_minute if boo else min_minute - delta_minute
                            if item_minute <= 0:
                                item_minute = 2
                            free_minute -= item_minute
                            item_instruction.time_in_lesson = item_minute
                        else:
                            if free_minute <= 0:
                                free_minute = 2
                            item_instruction.time_in_lesson = free_minute
                        db.session.add(item_instruction)
                        count_instruction_in_theme -= 1
                    db.session.commit()


def mix_instruction_in_programme():
    select_programme = prog_mod.ProgrammeLearning.query. \
        filter(prog_mod.ProgrammeLearning.access_status == current_user.access_user). \
        order_by(prog_mod.ProgrammeLearning.id_type_programme.asc()). \
        order_by(prog_mod.ProgrammeLearning.index_programme.asc()). \
        all()

    for item_prog in select_programme:
        select_theme_in_programme = prog_mod.ThemeInProgramme.query.\
            filter(prog_mod.ThemeInProgramme.id_programme_learning == item_prog.id).\
            all()
        for item_theme in select_theme_in_programme:
            select_instruction = inst_mod.InstructionWPD.query.\
                join(prog_mod.ListPositionInProgramme,
                     prog_mod.ListPositionInProgramme.id_programme_learning == item_prog.id).\
                join(prog_mod.InstructionForDivPos,
                     prog_mod.InstructionForDivPos.id_div_position == prog_mod.ListPositionInProgramme.id_div_position).\
                filter(and_(inst_mod.InstructionWPD.id == prog_mod.InstructionForDivPos.id_instruction,
                            inst_mod.InstructionWPD.id_theme_instruction == item_theme.id_std_theme_inst_wpd)).all()
            for item_instruction in select_instruction:
                select_time_instr_in_theme = prog_mod.TimeInstructionInTheme.query.\
                    filter(and_(prog_mod.TimeInstructionInTheme.id_instruction == item_instruction.id,
                                prog_mod.TimeInstructionInTheme.id_theme_in_programme == item_theme.id)).first()
                if select_time_instr_in_theme is None:
                    add_instruction = prog_mod.TimeInstructionInTheme(id_instruction=item_instruction.id,
                                                                      id_theme_in_programme=item_theme.id,
                                                                      access_status=current_user.access_user)
                    db.session.add(add_instruction)
                    db.session.commit()
            select_time_instr_in_theme = prog_mod.TimeInstructionInTheme.query.\
                filter(prog_mod.TimeInstructionInTheme.id_theme_in_programme == item_theme.id).\
                all()
            for item_instr in select_time_instr_in_theme:
                select_inst_in_div = prog_mod.InstructionForDivPos.query.join(prog_mod.ListPositionInProgramme,
                     prog_mod.ListPositionInProgramme.id_programme_learning == item_prog.id).\
                    filter(and_(prog_mod.InstructionForDivPos.id_instruction == item_instr.id_instruction,
                                prog_mod.InstructionForDivPos.id_div_position == prog_mod.ListPositionInProgramme.id_div_position)).first()
                if select_inst_in_div is None:
                    prog_mod.TimeInstructionInTheme.query.filter_by(id=item_instr.id).delete()
                    db.session.commit()