import datetime

import openpyxl as oxl
from flask_login import current_user
from sqlalchemy import and_

from app import db
from config import basedir
import models.instruction_models as inst_mod
import models.programme_learning_models as prog_mod
import models.downloads_models as down_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log

import procedure.clear_name_file as cf


def export_programme_assert():
    wb = oxl.Workbook()
    ws = wb.active
    ws.set_printer_settings(orientation='landscape', paper_size=9)

    select_member = work_mod.Working.query.\
        order_by(work_mod.Working.fio.asc()).\
        join(prog_mod.ProgrammeLearning, prog_mod.ProgrammeLearning.access_status == current_user.access_user).\
        join(prog_mod.MemberCommissionProgramme,
             prog_mod.ProgrammeLearning.id == prog_mod.MemberCommissionProgramme.id_programme_learning).\
        filter(work_mod.Working.id == prog_mod.MemberCommissionProgramme.id_member).all()

    row_num = 1
    for item_member in select_member:
        ws.cell(row_num, 1).value = item_member.fio
        position = work_log.ActionWorking.get_position_working(item_member, type_position='Основная')
        ws.cell(row_num, 2).value = position.position
        row_num += 1

    date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file = 'Список согласующих программы ' + current_user.login_user + ' ' + date_file + '.xlsx'
    name_file = cf.clear_name_file(name_file)
    href = basedir + '/download/' + name_file
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Список согласующих программы',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()


def export_programme_instruction():
    wb = oxl.Workbook()
    ws = wb.active
    ws.set_printer_settings(orientation='landscape', paper_size=9)

    select_instruction = inst_mod.InstructionWPD.query.\
        order_by(inst_mod.InstructionWPD.id_type_instruction.desc(), inst_mod.InstructionWPD.index_instruction.asc()).\
        all()
    select_programme = prog_mod.ProgrammeLearning.query.filter_by(access_status=current_user.access_user).all()
    index_programme = 2
    row_num = 1
    for item_instruction in select_instruction:
        row_num += 1
        ws.cell(row_num, 1).value = item_instruction.name_instruction
        ws.cell(row_num, 2).value = item_instruction.index_instruction

    for item_programme in select_programme:
        row_num = 1
        index_programme += 1
        ws.cell(row_num, index_programme).value = item_programme.name_programme
        for item_instruction in select_instruction:
            row_num += 1
            if prog_mod.InstructionInProgramme.query.filter(and_(prog_mod.InstructionInProgramme.id_programme ==
                                                                 item_programme.id,
                                                                 prog_mod.InstructionInProgramme.id_instruction ==
                                                                 item_instruction.id)).first():
                ws.cell(row_num, index_programme).value = '+'
            else:
                ws.cell(row_num, index_programme).value = '-'

    date_file_to_base = str(datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
    date_file = date_file_to_base.replace(":", "-")
    name_file_excel = 'Список инструкций в программах ' + current_user.login_user + ' ' + date_file + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Список инструкций в программах',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()
